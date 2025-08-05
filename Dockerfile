# Use NVIDIA CUDA base image for GPU support
FROM nvidia/cuda:11.8-devel-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV CUDA_HOME=/usr/local/cuda

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    git \
    wget \
    curl \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgcc-s1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY docker-requirements.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r docker-requirements.txt

# Copy the OOTDiffusion repository
COPY OOTDiffusion/ ./OOTDiffusion/

# Copy utility scripts
COPY docker_setup.py .
COPY api_server.py .
COPY verify_setup.py .

# Create directories for models and outputs
RUN mkdir -p /app/outputs && \
    mkdir -p /app/OOTDiffusion/checkpoints

# Download models during build (optional - can be done at runtime)
# RUN python3 docker_setup.py --download-models

# Expose port for API server
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["python3", "api_server.py"] 