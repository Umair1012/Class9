# Build and install Python dependencies.
FROM python:3.12-slim AS builder

COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir --prefix=/install -r /requirements.txt

# Create the final image with only runtime files.
FROM python:3.12-slim AS runtime

RUN groupadd --system app && \
    useradd --system --gid app --home-dir /app app

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY --from=builder /install /usr/local
COPY --chown=app:app app.py .
COPY --chown=app:app templates/ templates/

EXPOSE 5000

USER app

CMD ["python", "app.py"]
