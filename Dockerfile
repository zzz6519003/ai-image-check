FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-chi-sim \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md README.en.md MANIFEST.in LICENSE ./
COPY src ./src
RUN python -m pip install --no-cache-dir '.[c2pa]'

WORKDIR /images
ENTRYPOINT ["ai-image-check"]
