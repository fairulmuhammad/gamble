# Educational Gaming Algorithms Platform - Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Create necessary directories
RUN mkdir -p /app/data && \
    mkdir -p /app/logs

# Set appropriate permissions
RUN chmod +x educational_gaming_algorithms/web_platform/backend/start_server.py

# Expose the port
EXPOSE 8001

# Health check using the new endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1

# Change to backend directory and start the server
WORKDIR /app/educational_gaming_algorithms/web_platform/backend

# Command to run the application
CMD ["python", "start_server.py"]
