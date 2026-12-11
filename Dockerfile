FROM python:3.13-slim

WORKDIR /app

# Prevent python from writing pyc files and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python package dependencies
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    sqlalchemy \
    qrcode \
    pillow \
    email-validator \
    python-multipart \
    jinja2 \
    websockets \
    pyjwt

# Copy application source code
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY run.py .

# Expose port 8000
EXPOSE 8000

# Start server
CMD ["python", "run.py"]
