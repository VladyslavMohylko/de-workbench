# The ready-made pipeline: fetches everything from the data provider and fills
# the schemas ods, tdm and dwh. Started by "make etl", it runs once and stops.
FROM python:3.14-slim-bookworm@sha256:4d84f2ac464feeb211ba2fdc3e8766446938404b01ab71b16171404119d20b85
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /etl

COPY requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check --root-user-action=ignore -r requirements.txt

COPY etl.py erd.py challenge.py ./
COPY sql/ ./sql/

RUN useradd --system --no-create-home etl
USER etl

CMD ["python", "etl.py"]
