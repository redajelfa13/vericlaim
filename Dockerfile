# VeriClaim HTTP API (src/vericlaim/api.py). Rules pipeline on synthetic data; no model weights and no secrets inside.
# Optional models (YOLO photo check, Darija Whisper) are read from a mounted volume, see docker-compose.yml.
#   docker build -t vericlaim-api .
#   docker run --rm -p 8000:8000 vericlaim-api
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/src
WORKDIR /app

# extra packages for the optional models, e.g. --build-arg EXTRA_REQUIREMENTS=requirements-vision.txt
ARG EXTRA_REQUIREMENTS=""
COPY requirements-api.txt requirements-vision.txt requirements-ocr.txt ./
RUN pip install -r requirements-api.txt \
    && if [ -n "$EXTRA_REQUIREMENTS" ]; then pip install -r "$EXTRA_REQUIREMENTS"; fi

# the code reads its data next to src/ (paths relative to the repository root)
COPY src/ src/
COPY contracts/ contracts/
COPY data/synthetic-dataset/ data/synthetic-dataset/
COPY data/history/claims.json data/history/claims.json
COPY reports/fraud_model_weights.json reports/fraud_model_weights.json

RUN useradd --create-home --uid 10001 vericlaim
USER vericlaim

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"
CMD ["uvicorn", "vericlaim.api:app", "--host", "0.0.0.0", "--port", "8000"]
