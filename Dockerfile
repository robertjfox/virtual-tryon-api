# Use NVIDIA's PyTorch base image with CUDA support
FROM nvidia/cuda:11.8-runtime-ubuntu22.04

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    git \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY minimal_requirements.txt .
RUN pip3 install --no-cache-dir -r minimal_requirements.txt

# Install additional dependencies for better GPU performance
RUN pip3 install --no-cache-dir \
    xformers \
    accelerate

# Copy application files
COPY minimal_app.py .
COPY user_photo_male.png .

# Create a startup script for Runpod
RUN echo '#!/bin/bash\n\
echo "Starting Virtual Try-On API..."\n\
python3 minimal_app.py' > /app/start.sh && chmod +x /app/start.sh

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

# Start the application
CMD ["/app/start.sh"] 