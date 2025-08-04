# Runpod Deployment Guide

## Quick Deploy to Runpod

### Option 1: Docker Image Deployment (Recommended)

1. **Build and Push Docker Image**

   ```bash
   # Build the image locally
   docker build -t your-username/virtual-tryon-api .

   # Push to Docker Hub
   docker push your-username/virtual-tryon-api
   ```

2. **Deploy on Runpod**
   - Go to [runpod.io](https://runpod.io)
   - Click "Deploy a New Serverless Endpoint"
   - Select "Docker Image"
   - Enter your image: `your-username/virtual-tryon-api`
   - **GPU Settings:**
     - Select RTX 3090, RTX 4090, or A100 (recommended)
     - Memory: At least 24GB VRAM
   - **Container Settings:**
     - Container Port: `8000`
     - HTTP Port: `8000`
   - Click "Deploy"

### Option 2: GitHub Repository Deployment

1. **Push to GitHub**

   ```bash
   git add .
   git commit -m "Add Runpod deployment files"
   git push origin main
   ```

2. **Deploy on Runpod**
   - Select "GitHub Repo"
   - Connect your repository
   - Set startup command: `python3 runpod_app.py`
   - Configure same GPU settings as above

## Configuration

### Environment Variables (Optional)

- `PORT`: Server port (default: 8000)
- `CUDA_VISIBLE_DEVICES`: GPU selection

### GPU Requirements

- **Minimum**: RTX 3080 (12GB VRAM)
- **Recommended**: RTX 4090 (24GB VRAM) or A100
- **CPU Fallback**: Works but very slow (60+ seconds per image)

## Testing Your Deployment

Once deployed, test with curl:

```bash
# Replace YOUR_RUNPOD_URL with your actual endpoint
curl -X POST "YOUR_RUNPOD_URL/tryon" \
  -F "person_image=@user_photo_male.png" \
  -F "prompt=professional photo of person wearing a stylish blue suit" \
  --output result.png
```

## API Endpoints

- `GET /`: Service status and info
- `GET /health`: Health check with GPU info
- `POST /tryon`: Main virtual try-on endpoint
  - `person_image`: Image file (JPG/PNG)
  - `prompt`: Text description of desired clothing/style

## Performance

- **GPU (RTX 4090)**: ~2-3 seconds per image
- **GPU (RTX 3090)**: ~4-5 seconds per image
- **CPU**: 60+ seconds per image (not recommended)

## Troubleshooting

1. **Model Loading Issues**: Ensure sufficient VRAM (20GB+ recommended)
2. **Out of Memory**: Reduce image size or use CPU offload
3. **Slow Performance**: Verify GPU is available with `/health` endpoint

## Cost Optimization

- Use **On-Demand** pods for testing
- Use **Spot** instances for production (cheaper)
- Consider **Serverless** endpoints for variable traffic
- Stop pods when not in use

## Next Steps

1. Deploy and test your endpoint
2. Integrate with your frontend application
3. Monitor performance and costs
4. Scale as needed
