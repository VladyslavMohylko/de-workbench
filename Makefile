# Shortcuts for the workbench. Run "make" to see what you can do.
#
# How to read this file:
#   target: other-target     "make target" first runs other-target, then the lines below it
#   @command                 run the command without printing it first
#   $(NAME)                  a variable of this Makefile
#   $$name                   a variable of the shell command
#   $*                       the part that replaced "%", e.g. "zeppelin" in start-zeppelin

SHELL := /bin/bash
.DEFAULT_GOAL := help
.NOTPARALLEL:

# Read the settings: first the defaults, then your own values from .env (if it exists).
include .env.example
-include .env

# Short name -> name of the service in docker-compose.yml
SERVICE_provider := data-provider
SERVICE_zeppelin := zeppelin
SERVICE_postgres := postgres

# Short name -> setting in .env with the port on your computer, and the port inside Docker
PORT_NAME_provider := PROVIDER_PORT
PORT_NAME_zeppelin := ZEPPELIN_PORT
PORT_NAME_postgres := POSTGRES_PORT
INNER_PORT_provider := 8000
INNER_PORT_zeppelin := 8080
INNER_PORT_postgres := 5432

# Without this, every build gets a new time stamp and "make start" would replace containers
# that are already running, so you would lose the variables in your open notebook.
export BUILDX_NO_DEFAULT_ATTESTATIONS := 1

# "up" = create and start the containers, then wait until they report "healthy".
UP := docker compose up --detach --wait --wait-timeout 300

.PHONY: help start stop restart status logs init psql clean etl docs \
  start-provider   start-zeppelin   start-postgres \
  stop-provider    stop-zeppelin    stop-postgres \
  restart-provider restart-zeppelin restart-postgres \
  status-provider  status-zeppelin  status-postgres \
  logs-provider    logs-zeppelin    logs-postgres \
  init-provider    init-zeppelin    init-postgres \
  info-provider    info-zeppelin    info-postgres \
  check-docker check-port-provider check-port-zeppelin check-port-postgres \
  env-file first-run-note

help:
	@echo ""
	@echo "Data engineering workbench"
	@echo ""
	@echo "  make start      Start everything (the first time takes a while)"
	@echo "  make stop       Stop everything. Your data and notebooks are kept"
	@echo "  make restart    Stop, then start again (do this after changing .env)"
	@echo "  make status     Show what is running"
	@echo "  make logs       Show the messages of all services (Ctrl+C to leave)"
	@echo "  make init       Build the images and create the database schemas"
	@echo ""
	@echo "  make psql       Open a SQL prompt in the database (\\q to leave)"
	@echo "  make etl        Run the ready-made pipeline: fills ods, tdm and dwh"
	@echo "  make docs       Write docs/: the dwh diagram and the SQL challenge with answers"
	@echo "  make clean      DELETE database, files and libraries (not notebooks). Asks first"
	@echo ""
	@echo "To work with one service only, add -provider, -zeppelin or -postgres:"
	@echo "  make restart-zeppelin     make logs-provider     make init-postgres"
	@echo ""
	@echo "New here? Type: make start"
	@echo ""

# ---------------------------------------------------------------- everything

start: check-docker env-file check-port-provider check-port-zeppelin check-port-postgres first-run-note
	@echo "Building the images..."
	@docker compose build || { $(BUILD_FAILED); }
	@echo "Starting the services and waiting until they are ready (1-2 minutes)..."
	@$(UP) || { $(START_FAILED); }
	@echo ""
	@echo "Everything is running. Open these in your browser:"
	@echo ""
	@$(MAKE) --no-print-directory info-zeppelin info-provider info-postgres
	@echo ""
	@echo "Begin with the notebook \"Start Here\" in Zeppelin. To stop: make stop"

stop: check-docker
	@docker compose stop
	@echo "Stopped. Your database, notebooks and files are kept. Continue with: make start"

restart: stop start

status: check-docker
	@docker compose ps --all --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
	@echo ""
	@echo "\"healthy\" = ready to use. Nothing listed, or \"Exited\"? Run: make start"

logs: check-docker
	@echo "Showing the latest messages. Press Ctrl+C to leave (nothing is stopped)."
	@docker compose logs --follow --tail 100

init: init-provider init-zeppelin init-postgres
	@echo "All set. Next: make start"

# ---------------------------------------------------------------- one service

# Zeppelin needs the other two, so Docker starts them as well.
start-zeppelin: check-docker check-port-provider check-port-postgres first-run-note

start-provider start-zeppelin: start-%: check-docker env-file check-port-%
	@docker compose build $(SERVICE_$*) || { $(BUILD_FAILED); }
	@$(UP) $(SERVICE_$*) || { $(START_FAILED); }
	@echo ""
	@$(MAKE) --no-print-directory info-$*

# Postgres is a ready-made image, so there is nothing to build.
start-postgres: check-docker env-file check-port-postgres
	@$(UP) postgres || { $(START_FAILED); }
	@echo ""
	@$(MAKE) --no-print-directory info-postgres

stop-provider stop-zeppelin stop-postgres: stop-%: check-docker
	@docker compose stop $(SERVICE_$*)
	@echo "Stopped $(SERVICE_$*). Nothing was deleted. Continue with: make start-$*"

restart-provider restart-zeppelin restart-postgres: restart-%: stop-% start-%

status-provider status-zeppelin status-postgres: status-%: check-docker
	@docker compose ps --all --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}' $(SERVICE_$*)

logs-provider logs-zeppelin logs-postgres: logs-%: check-docker
	@echo "Showing the latest messages. Press Ctrl+C to leave (nothing is stopped)."
	@docker compose logs --follow --tail 100 $(SERVICE_$*)

init-zeppelin: check-docker first-run-note

init-provider init-zeppelin: init-%: check-docker env-file
	@docker compose build $(SERVICE_$*)
	@echo "The image of $(SERVICE_$*) is ready."

# Runs postgres/init.sql. Safe to repeat: it only creates schemas that are missing.
init-postgres: check-docker env-file check-port-postgres
	@$(UP) postgres || { $(START_FAILED); }
	@docker compose exec -T postgres sh -c \
	  'psql --quiet -v ON_ERROR_STOP=1 -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"' < postgres/init.sql
	@echo "The database schemas ods, tdm and dwh are ready. Existing data was not touched."

# ---------------------------------------------------------------- extras

psql: check-docker
	@if [ -z "$$(docker compose ps --quiet --status running postgres)" ]; then \
	  echo "The database is not running. Start it first: make start-postgres"; exit 1; fi
	@docker compose exec postgres sh -c 'exec psql -P pager=off -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

# The ready-made pipeline. Starts the database and the data provider if needed,
# runs once and stops. Safe to repeat.
etl: check-docker env-file check-port-provider check-port-postgres
	@docker compose build etl || { $(BUILD_FAILED); }
	@echo "Running the pipeline (usually less than a minute)."
	@docker compose run --rm etl || { echo ""; echo "The pipeline failed. The message above says why. Your data from the last good run is still there."; exit 1; }
	@echo ""
	@echo "ods, tdm and dwh are filled. Connect Power BI or any SQL tool:"
	@$(MAKE) --no-print-directory info-postgres

# Reads the dwh tables from the database and writes docs/dwh-erd.md, then runs every
# query of the SQL challenge and writes the exercises, answers and queries to docs/.
# For maintainers: run it after "make etl" when the pipeline or the challenge changed.
docs: check-docker env-file check-port-provider check-port-postgres
	@docker compose build etl || { $(BUILD_FAILED); }
	@docker compose run --rm --user "$$(id -u):$$(id -g)" -v "$(CURDIR)/docs:/out" etl \
	  sh -c 'python erd.py /out/dwh-erd.md && python challenge.py /out'

clean: check-docker
	@echo "This permanently DELETES:"
	@echo "  - the database with all your tables"
	@echo "  - the files in Zeppelin's /data/files"
	@echo "  - the Python libraries you installed"
	@echo "There is no undo. To only switch things off, use \"make stop\" instead."
	@echo "Your notebooks are kept: they are files in zeppelin/notebooks."
	@echo ""
	@read -r -p "Type yes to delete everything: " answer; \
	if [ "$$answer" = "yes" ]; then \
	  docker compose down --volumes --remove-orphans && echo "Deleted. For a fresh start: make start"; \
	else \
	  echo "Nothing was deleted."; \
	fi

# ---------------------------------------------------------------- helpers

info-provider:
	@echo "  Car parts page     http://localhost:$(PROVIDER_PORT)"
	@echo "  API documentation  http://localhost:$(PROVIDER_PORT)/docs"

info-zeppelin:
	@echo "  Zeppelin           http://localhost:$(ZEPPELIN_PORT)   (no login needed)"

info-postgres:
	@echo "  Postgres           host localhost, port $(POSTGRES_PORT), database $(POSTGRES_DB)"
	@echo "                     user $(POSTGRES_USER), password $(POSTGRES_PASSWORD)"
	@echo "                     (inside Zeppelin: host postgres, port 5432)"

# Creates your personal .env file the first time.
env-file:
	@if [ ! -f .env ]; then \
	  cp .env.example .env && echo "Created the settings file .env (copied from .env.example)."; fi

# Stops with an explanation if Docker is missing or not running.
check-docker:
	@if ! command -v docker >/dev/null; then \
	  echo ""; \
	  echo "Docker is not installed (or this terminal cannot find it)."; \
	  echo "  1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/"; \
	  echo "  2. Start it and wait until it says it is running."; \
	  echo "  3. Windows: in Docker Desktop open Settings > Resources > WSL integration"; \
	  echo "     and switch it on for your Linux distribution."; \
	  echo "  4. Open a new terminal and try again."; \
	  echo ""; exit 1; \
	fi
	@if ! problem=$$(docker ps 2>&1 >/dev/null); then \
	  echo ""; \
	  echo "Docker is installed, but it does not answer. Most likely it is not running."; \
	  echo "  - Start Docker Desktop, wait until it says it is running, then try again."; \
	  echo "  - Windows: also check Settings > Resources > WSL integration in Docker Desktop."; \
	  echo ""; \
	  echo "Docker said: $$problem"; \
	  echo ""; exit 1; \
	fi
	@if ! docker compose version >/dev/null 2>&1; then \
	  echo "Your Docker has no \"docker compose\" command. Please update Docker Desktop."; exit 1; fi

# Stops with an explanation if another program already uses the port.
# A port that is used by our own running container is fine. After "make stop" Docker needs
# a moment to let go of the ports, so we look up to 10 times before we complain.
check-port-provider check-port-zeppelin check-port-postgres: check-port-%: check-docker
	@port=$(strip $($(PORT_NAME_$*))); \
	ours=$$(docker compose port $(SERVICE_$*) $(INNER_PORT_$*) 2>/dev/null); \
	if [ "$${ours##*:}" = "$$port" ]; then exit 0; fi; \
	for try in 1 2 3 4 5 6 7 8 9 10; do \
	  (exec 3<>"/dev/tcp/localhost/$$port") 2>/dev/null || exit 0; \
	  sleep 0.5; \
	done; \
	echo ""; \
	echo "Port $$port is already used by another program, so $(SERVICE_$*) cannot start."; \
	echo "  Either close that program, or open the file .env, change the number in"; \
	echo "  $(PORT_NAME_$*)=$$port (for example to $$((port + 1))), save it and try again."; \
	echo ""; exit 1

# Sets expectations before the long first build.
first-run-note: check-docker
	@if ! docker image inspect de-workbench-zeppelin >/dev/null 2>&1; then \
	  echo ""; \
	  echo "First run: Docker now downloads about 1.2 GB and builds the images."; \
	  echo "This usually takes 5 to 15 minutes, longer on slow internet. Please have about"; \
	  echo "5 GB of free disk space. Next time it takes a minute or two."; \
	  echo ""; \
	fi

# What to do when a build fails: if the images from last time are still there, use those
# (so "make start" also works without internet). Otherwise explain, then stop.
define BUILD_FAILED
echo ""; \
if docker image inspect de-workbench-zeppelin de-workbench-data-provider >/dev/null 2>&1; then \
  echo "NOTE: building failed (see above), maybe because there is no internet connection."; \
  echo "Continuing with the images that were built earlier."; \
else \
  echo "Building failed. The reason is in the last lines above. Common causes:"; \
  echo "  - no internet connection, or the download was interrupted: just try again"; \
  echo "  - no free disk space"; \
  echo ""; exit 1; \
fi
endef

# What to do when the services do not become healthy: explain, then stop.
define START_FAILED
echo ""; \
echo "Something did not start properly. What you can do:"; \
echo "  - \"port is already allocated\" or \"ports are not available\" above?"; \
echo "    Change the matching ..._PORT number in the file .env and try again."; \
echo "  - See which service has a problem:   make status"; \
echo "  - Read its messages:                 make logs"; \
echo "  - Often it is enough to try again:   make start"; \
echo ""; exit 1
endef
