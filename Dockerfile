FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY config ./config
RUN python -m pip install --no-cache-dir .
RUN useradd --system --uid 10001 --create-home sam2
USER 10001:10001
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD ["sam2-ready"]
CMD ["sam2-ready"]
