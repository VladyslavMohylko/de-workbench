# Apache Zeppelin with Python 3.14.
#
# The official apache/zeppelin image is about 10 GB, so we assemble a small one:
# official Python image + Java + the official Zeppelin download, keeping only
# the interpreters (paragraph types) this workbench needs.

# "@sha256:..." pins the exact version of an image. Without it, every update of the
# Python image would make Docker forget its work and download Zeppelin again.
FROM python:3.14-slim-bookworm@sha256:4d84f2ac464feeb211ba2fdc3e8766446938404b01ab71b16171404119d20b85 AS python-base

# ---------- stage 1: download and unpack Zeppelin (thrown away afterwards) ----------
FROM python-base AS download

ARG ZEPPELIN_VERSION=0.12.1
ARG ZEPPELIN_SHA512=026505894534903fb9042bc86eb94fe9ec25a70745533d8cc59ed9963a249eca11443f6295dfa37e00579283d9b55c7ed10912dee255b68d474ceb40c2184938
ARG POSTGRES_JDBC_VERSION=42.7.15
ARG POSTGRES_JDBC_SHA256=9776fca62dfc84f312d5c1aff9791f6f3cf56d518a8eca4a3a8dca7a95ef8881

RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends curl ca-certificates >/dev/null \
 && rm -rf /var/lib/apt/lists/*

# The fast mirror only keeps recent releases, so fall back to the Apache archive.
# About 740 MB: this is the slow step, but Docker remembers it for next time.
RUN set -eu; \
    name="zeppelin-${ZEPPELIN_VERSION}-bin-all"; \
    path="zeppelin/zeppelin-${ZEPPELIN_VERSION}/${name}.tgz"; \
    curl -fSL --retry 3 -o /tmp/zeppelin.tgz "https://dlcdn.apache.org/${path}" \
      || curl -fSL --retry 3 -o /tmp/zeppelin.tgz "https://archive.apache.org/dist/${path}"; \
    echo "${ZEPPELIN_SHA512}  /tmp/zeppelin.tgz" | sha512sum -c -; \
    mkdir /opt/zeppelin; \
    tar -xzf /tmp/zeppelin.tgz -C /opt/zeppelin --strip-components=1 --no-same-owner \
      --exclude="${name}/notebook/*" \
      --exclude="${name}/plugins/Launcher" \
      --exclude="${name}/scripts"; \
    rm /tmp/zeppelin.tgz; \
    find /opt/zeppelin/interpreter -mindepth 1 -maxdepth 1 -type d \
      ! -name python ! -name jdbc ! -name sh ! -name md ! -name angular \
      -exec rm -rf {} +

# Zeppelin's general database interpreter is called "jdbc". Its folder name must
# match the paragraph type, so rename it to get %postgres, and add the driver.
RUN set -eu; \
    cd /opt/zeppelin/interpreter; \
    mv jdbc postgres; \
    curl -fsSL --retry 3 -o postgres/postgresql.jar \
      "https://repo1.maven.org/maven2/org/postgresql/postgresql/${POSTGRES_JDBC_VERSION}/postgresql-${POSTGRES_JDBC_VERSION}.jar"; \
    echo "${POSTGRES_JDBC_SHA256}  postgres/postgresql.jar" | sha256sum -c -

# Send Zeppelin's log to the screen, so "docker logs" / "make logs-zeppelin" shows it.
RUN sed -i 's/^log4j.rootLogger *=.*/log4j.rootLogger = INFO, stdout/' /opt/zeppelin/conf/log4j.properties

# ---------- stage 2: the image that actually runs ----------
FROM python-base

# procps provides "kill", which Zeppelin uses to cancel a running paragraph.
# tini is a tiny init process that cleans up finished child processes.
RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends curl procps tini >/dev/null \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 1000 --shell /bin/bash zeppelin \
 && mkdir -p /data /opt/venv /notebooks \
 && chown zeppelin:zeppelin /data /opt/venv /notebooks

COPY --from=eclipse-temurin:11-jre-jammy@sha256:89de345dad2c8d1049b3239536789c510dc0477fb021a4dd78c4a83202b604bb /opt/java/openjdk /opt/java/openjdk
COPY --from=download --chown=zeppelin:zeppelin /opt/zeppelin /opt/zeppelin

USER zeppelin

# The learner's Python environment. It starts empty on purpose: installing
# libraries is part of the exercise. It is a volume, so they stay installed.
RUN python -m venv /opt/venv

COPY --chown=zeppelin:zeppelin entrypoint.sh configure_interpreters.py move_notebooks.py /opt/workbench/

# OUTPUT_LIMIT is the biggest result one paragraph may show, in bytes. The default
# of 100 KB would cut off longer text, such as the whole catalog printed as JSON.
# Notebooks are plain files in /notebooks (the project folder zeppelin/notebooks,
# mounted by docker-compose.yml). VFSNotebookRepo stores them without Zeppelin's
# own git history, which would put a .git folder inside the project.
ENV JAVA_HOME=/opt/java/openjdk \
    PATH=/opt/venv/bin:/opt/java/openjdk/bin:$PATH \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ZEPPELIN_HOME=/opt/zeppelin \
    ZEPPELIN_ADDR=0.0.0.0 \
    ZEPPELIN_RUN_MODE=local \
    ZEPPELIN_NOTEBOOK_DIR=/notebooks \
    ZEPPELIN_NOTEBOOK_STORAGE=org.apache.zeppelin.notebook.repo.VFSNotebookRepo \
    ZEPPELIN_INTERPRETER_GROUP_DEFAULT=python \
    ZEPPELIN_INTERPRETER_OUTPUT_LIMIT=2000000 \
    ZEPPELIN_MEM=-Xmx512m \
    ZEPPELIN_INTP_MEM=-Xmx512m \
    USE_HADOOP=false

VOLUME ["/data", "/opt/venv"]
EXPOSE 8080

HEALTHCHECK --interval=5s --timeout=5s --start-period=90s --retries=12 \
  CMD curl -fsS http://localhost:8080/api/version || exit 1

ENTRYPOINT ["tini", "--", "/opt/workbench/entrypoint.sh"]
