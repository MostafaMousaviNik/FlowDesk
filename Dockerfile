# Multi-stage lean Python 3.12 image for Pulse v2
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies (build-essential, libffi for cryptography/pywebpush)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libffi-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy project source files
COPY . /app/

# Collect static files & run initial migrations
RUN python manage.py collectstatic --noinput || true

EXPOSE 8000

# Entrypoint script
CMD ["sh", "-c", "python manage.py migrate && python seed_demo_data.py && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3"]
