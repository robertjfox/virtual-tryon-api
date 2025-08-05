# 🚀 GPU Deployment Guide for OOTDiffusion

This guide covers deploying OOTDiffusion to various GPU hosting platforms for fast inference.

## 📋 Requirements

- **GPU Memory**: Minimum 12GB VRAM (RTX 3060, A4000, or better)
- **Storage**: ~15GB for models and container
- **RAM**: 8GB+ system memory

## 🐳 Building the Docker Image

### Option 1: Build Locally

```bash
# Build the image
docker build -t ootdiffusion-gpu .

# Test locally (requires NVIDIA Docker)
docker run --gpus all -p 8000:8000 ootdiffusion-gpu
```

### Option 2: Pre-built Image

```bash
# Pull from registry (when available)
docker pull your-registry/ootdiffusion-gpu:latest
```

## ☁️ Platform-Specific Deployments

### 1. RunPod (Recommended for beginners)

**Step 1**: Create account at [runpod.io](https://runpod.io)

**Step 2**: Deploy custom container

```yaml
Container Image: your-registry/ootdiffusion-gpu:latest
Container Disk: 20GB
Exposed HTTP Ports: 8000
Environment Variables:
  PORT: 8000
  CUDA_VISIBLE_DEVICES: 0
```

**Step 3**: Access your API

- Your endpoint will be: `https://your-pod-id-8000.proxy.runpod.net`
- Test: `curl https://your-pod-id-8000.proxy.runpod.net/health`

### 2. Vast.ai (Best for cost optimization)

**Step 1**: Create account at [vast.ai](https://vast.ai)

**Step 2**: Search for instances

```bash
# Recommended specs
GPU: RTX 4090, A6000, or similar (12GB+ VRAM)
vCPUs: 4+
RAM: 16GB+
Disk: 50GB+
```

**Step 3**: Launch with custom image

```bash
# SSH into your instance
ssh root@your-instance-ip

# Pull and run
docker run --gpus all -d -p 8000:8000 \
  --name ootdiffusion \
  --restart unless-stopped \
  your-registry/ootdiffusion-gpu:latest
```

### 3. Google Cloud Platform

**Step 1**: Setup VM with GPU

```bash
# Create GPU-enabled VM
gcloud compute instances create ootdiffusion-vm \
  --zone=us-central1-a \
  --machine-type=n1-standard-4 \
  --accelerator=type=nvidia-tesla-t4,count=1 \
  --image-family=cos-stable \
  --image-project=cos-cloud \
  --boot-disk-size=50GB \
  --metadata startup-script='#!/bin/bash
    docker run --gpus all -d -p 8000:8000 \
      --name ootdiffusion \
      --restart unless-stopped \
      your-registry/ootdiffusion-gpu:latest'
```

**Step 2**: Setup firewall

```bash
gcloud compute firewall-rules create allow-ootdiffusion \
  --allow tcp:8000 \
  --target-tags ootdiffusion
```

### 4. AWS (EC2 + ECS)

**Step 1**: Launch GPU instance

```bash
# Use Deep Learning AMI with GPU support
Instance Type: g4dn.xlarge or p3.2xlarge
AMI: Deep Learning AMI (Ubuntu)
Storage: 50GB EBS
```

**Step 2**: Deploy container

```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Install Docker if needed
sudo apt update
sudo apt install docker.io nvidia-docker2

# Run container
sudo docker run --gpus all -d -p 8000:8000 \
  --name ootdiffusion \
  --restart unless-stopped \
  your-registry/ootdiffusion-gpu:latest
```

### 5. Modal (Serverless GPU)

Create `modal_deploy.py`:

```python
import modal

image = modal.Image.from_registry("your-registry/ootdiffusion-gpu:latest")

stub = modal.Stub("ootdiffusion", image=image)

@stub.function(gpu="T4", timeout=300)
@modal.web_endpoint(method="POST")
def try_on(model_image, garment_image):
    # Your inference code here
    pass

if __name__ == "__main__":
    stub.deploy("ootdiffusion")
```

## 📊 Performance Benchmarks

| GPU Model | VRAM | Inference Time\* | Cost/Hour\*\* |
| --------- | ---- | ---------------- | ------------- |
| RTX 3060  | 12GB | ~45s             | $0.15         |
| RTX 4090  | 24GB | ~15s             | $0.80         |
| A4000     | 16GB | ~30s             | $0.50         |
| A6000     | 48GB | ~12s             | $1.20         |
| V100      | 32GB | ~20s             | $2.50         |

\*Single image, 20 steps, scale 2.0  
\*\*Approximate hourly rates vary by provider

## 🔧 Optimization Tips

### Memory Optimization

```python
# In your deployment, use these settings for lower VRAM usage
{
  "steps": 10,        # Reduce from 20
  "scale": 1.5,       # Reduce from 2.0
  "samples": 1,       # Generate one image at a time
  "model_type": "hd"  # Use half-body model
}
```

### Speed Optimization

```python
# For faster inference (higher VRAM usage)
{
  "steps": 20,
  "scale": 2.0,
  "samples": 4,       # Generate multiple samples
  "batch_size": 2     # Process multiple requests together
}
```

## 🛠️ Monitoring & Debugging

### Health Checks

```bash
# Check if container is running
curl https://your-endpoint/health

# Get detailed status
curl https://your-endpoint/status
```

### Logs

```bash
# View container logs
docker logs ootdiffusion

# Follow logs in real-time
docker logs -f ootdiffusion
```

### GPU Monitoring

```bash
# Inside container
nvidia-smi

# Monitor GPU usage
watch -n 1 nvidia-smi
```

## 💰 Cost Optimization

1. **Use spot instances** where available (AWS, GCP)
2. **Auto-shutdown** when idle
3. **Choose right GPU** for your needs:
   - Development: RTX 3060 (12GB)
   - Production: RTX 4090 (24GB)
   - High-volume: A6000 (48GB)

## 🔐 Security Considerations

1. **API Authentication**:

   ```python
   # Add to api_server.py
   from fastapi.security import HTTPBearer

   security = HTTPBearer()

   @app.post("/try-on")
   async def try_on(token: str = Depends(security)):
       # Verify token
   ```

2. **Rate Limiting**:

   ```python
   from slowapi import Limiter

   limiter = Limiter(key_func=get_remote_address)

   @app.post("/try-on")
   @limiter.limit("5/minute")
   async def try_on():
       # Your code
   ```

3. **HTTPS**: Always use HTTPS in production

## 📞 Support

- Check logs for errors
- Monitor GPU memory usage
- Ensure models are downloaded correctly
- Verify network connectivity

## 🚀 Next Steps

1. Choose your hosting platform
2. Build and push your Docker image
3. Deploy following platform instructions
4. Test with example images
5. Integrate with your application

Happy deploying! 🎉
