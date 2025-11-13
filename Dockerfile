# =======================
# Base Image
# =======================
FROM python:3.11-slim

# Environment settings
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH="/app"

# =======================
# Install system packages
# =======================
# We need:
# - time: for /usr/bin/time (HRLDAS timing)
# - bash: for your HRLDAS shell script
# - procps, coreutils, findutils: general utilities
# - build-essential: in case your deps need compiling
# - curl, wget: optional but useful
# - ca-certificates: HTTPS support
# - locales: ensure UTF-8 works (important for logs)
RUN apt-get update && apt-get install -y \
    bash \
    time \
    coreutils \
    findutils \
    procps \
    build-essential \
    curl \
    wget \
    ca-certificates \
    locales \
  && rm -rf /var/lib/apt/lists/*

# UTF-8 locale
RUN sed -i 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen && \
    locale-gen
ENV LANG="en_US.UTF-8"
ENV LC_ALL="en_US.UTF-8"

# =======================
# Working directory
# =======================
WORKDIR /app

# =======================
# Install Python deps
# =======================
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# =======================
# Copy application code
# =======================
COPY . .

# =======================
# Expose API port
# =======================
EXPOSE 8000

# =======================
# Default command
# =======================
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "server:app"]
