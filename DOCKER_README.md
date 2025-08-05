# 🐳 OOTDiffusion Docker Deployment

This directory contains everything needed to deploy OOTDiffusion as a GPU-accelerated API service using Docker.

## 🚀 Quick Start

### 1. Build and Test Locally

```bash
# Make the script executable
chmod +x build_and_deploy.sh

# Build, test, and deploy
./build_and_deploy.sh all
```

### 2. Access the API

```bash
# Check health
curl http://localhost:8000/health

# Get status
curl http://localhost:8000/status

# Test with example images (requires Python)
python3 test_client.py
```

## 📁 Files Overview

### Core Docker Files

- **`Dockerfile`** - Multi-stage GPU-optimized container
- **`docker-compose.yml`** - Local deployment with GPU support
- **`docker-requirements.txt`** - GPU-optimized Python dependencies

### Setup & Configuration

- **`docker_setup.py`** - Model download and environment setup
- **`api_server.py`** - FastAPI server with virtual try-on endpoints
- **`build_and_deploy.sh`** - Automated build and deployment script

### Testing & Documentation

- **`test_client.py`** - API client and testing utilities
- **`deploy_gpu.md`** - Comprehensive deployment guide for cloud platforms
- **`DOCKER_README.md`** - This file

## 🛠️ Build Commands

```bash
# Build only
./build_and_deploy.sh build

# Test the built image
./build_and_deploy.sh test

# Deploy locally
./build_and_deploy.sh deploy

# Push to registry (configure REGISTRY first)
./build_and_deploy.sh push
```

## 🔧 Configuration

### Environment Variables

```bash
export REGISTRY="your-registry.com"  # For pushing images
export PORT=8000                     # Local port
```

### Docker Build Args

```bash
# Custom CUDA version
docker build --build-arg CUDA_VERSION=11.8 .

# Development mode (no model download)
docker build --build-arg DOWNLOAD_MODELS=false .
```

## 📊 API Endpoints

### Health & Status

- `GET /` - API information
- `GET /health` - Health check
- `GET /status` - Detailed status with GPU info

### Virtual Try-On

- `POST /try-on` - Upload images as files
- `POST /try-on-url` - Use image URLs (planned)

### Example API Call

```python
import requests

# Prepare images
files = {
    'model_image': open('person.jpg', 'rb'),
    'garment_image': open('shirt.jpg', 'rb')
}

# Parameters
data = {
    'category': 0,      # 0=upperbody, 1=lowerbody, 2=dress
    'scale': 2.0,       # Guidance scale
    'steps': 20,        # Denoising steps
    'samples': 1,       # Number of outputs
    'model_type': 'hd'  # 'hd' or 'dc'
}

# Make request
response = requests.post(
    'http://localhost:8000/try-on',
    files=files,
    data=data
)

# Get results
if response.status_code == 200:
    result = response.json()
    # result['images'] contains base64 encoded images
```

## 🚀 Cloud Deployment

### RunPod (Easiest)

1. Sign up at [runpod.io](https://runpod.io)
2. Create new pod with custom container
3. Use image: `your-registry/ootdiffusion-gpu:latest`
4. Set ports: `8000`
5. Deploy and access via provided URL

### Vast.ai (Cost-effective)

1. Browse instances at [vast.ai](https://vast.ai)
2. Filter: GPU ≥12GB, RAM ≥16GB
3. SSH into instance and run:
   ```bash
   docker run --gpus all -d -p 8000:8000 \
     --name ootdiffusion \
     your-registry/ootdiffusion-gpu:latest
   ```

### Other Platforms

See `deploy_gpu.md` for detailed guides for:

- Google Cloud Platform
- AWS EC2
- Azure
- Modal.com (serverless)

## 💡 Performance Tips

### GPU Requirements

- **Minimum**: 12GB VRAM (RTX 3060, Tesla T4)
- **Recommended**: 16GB+ VRAM (RTX 4090, A4000)
- **Optimal**: 24GB+ VRAM (A6000, V100)

### Speed Optimization

```python
# Fast settings (lower quality)
{
    "steps": 10,
    "scale": 1.5,
    "samples": 1
}

# Quality settings (slower)
{
    "steps": 30,
    "scale": 2.5,
    "samples": 4
}
```

### Memory Optimization

- Use `model_type: "hd"` for half-body (less VRAM)
- Reduce batch size for multiple requests
- Monitor GPU memory with `nvidia-smi`

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs ootdiffusion

# Check GPU access
docker run --gpus all nvidia/cuda:11.8-base nvidia-smi
```

### Models Not Loading

```bash
# Force model download
docker exec ootdiffusion python3 docker_setup.py --download-models

# Check disk space
docker exec ootdiffusion df -h
```

### Slow Performance

```bash
# Check GPU utilization
docker exec ootdiffusion nvidia-smi

# Monitor API status
curl http://localhost:8000/status
```

### API Errors

```bash
# View detailed logs
docker logs -f ootdiffusion

# Test with example client
python3 test_client.py --url http://localhost:8000
```

## 📈 Monitoring

### Health Checks

```bash
# Automated health monitoring
watch -n 30 curl -s http://localhost:8000/health
```

### Performance Metrics

```bash
# GPU monitoring
watch -n 1 nvidia-smi

# Container stats
docker stats ootdiffusion
```

### Logging

```bash
# View logs
docker logs ootdiffusion

# Follow logs
docker logs -f ootdiffusion

# Save logs
docker logs ootdiffusion > ootd.log 2>&1
```

## 🔐 Production Considerations

### Security

- Add API authentication
- Use HTTPS in production
- Implement rate limiting
- Validate input images

### Scaling

- Use load balancers for multiple instances
- Implement request queuing
- Consider serverless options for variable load

### Monitoring

- Set up health check endpoints
- Monitor GPU memory usage
- Track response times
- Log errors and usage

## 📞 Support

### Getting Help

1. Check the logs first: `docker logs ootdiffusion`
2. Test with the client: `python3 test_client.py`
3. Verify GPU access: `nvidia-smi`
4. Check the deployment guide: `deploy_gpu.md`

### Common Solutions

- **Out of memory**: Reduce batch size or use smaller model
- **Slow inference**: Check GPU utilization and model loading
- **Connection refused**: Verify port mapping and firewall rules
- **Model errors**: Re-download models with setup script

## 🎯 Next Steps

1. **Development**: Test locally with `./build_and_deploy.sh`
2. **Production**: Choose cloud platform from `deploy_gpu.md`
3. **Integration**: Use `test_client.py` as reference for your app
4. **Optimization**: Tune parameters for your use case

Happy deploying! 🚀
