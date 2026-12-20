# "@sha256:..." pins the exact version of an image, so an update of that image
# never triggers a new build.

# Step 1: build the web page.
FROM node:24-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f AS ui
WORKDIR /ui
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Step 2: the image that runs. It holds the API and the finished web page, but no Node.js.
FROM python:3.14-slim-bookworm@sha256:4d84f2ac464feeb211ba2fdc3e8766446938404b01ab71b16171404119d20b85
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check --root-user-action=ignore -r requirements.txt

COPY backend/ ./
COPY --from=ui /ui/dist ./static
# The files behind the OpenAPI page at /docs, so that it works without internet.
COPY --from=ui \
    /ui/node_modules/swagger-ui-dist/swagger-ui-bundle.js \
    /ui/node_modules/swagger-ui-dist/swagger-ui.css \
    /ui/node_modules/swagger-ui-dist/favicon-32x32.png \
    ./static/swagger-ui/

RUN useradd --system --no-create-home provider
USER provider
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

# One worker only: the catalog lives in the memory of this process.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
