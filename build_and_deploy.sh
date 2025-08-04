#!/bin/bash

# Virtual Try-On API - Build and Deploy Script for Runpod
# Usage: ./build_and_deploy.sh [your-dockerhub-username]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Virtual Try-On API - Runpod Deployment Builder${NC}"
echo "=================================================="

# Get Docker Hub username
if [ -z "$1" ]; then
    echo -e "${YELLOW}Enter your Docker Hub username:${NC}"
    read -r DOCKER_USERNAME
else
    DOCKER_USERNAME=$1
fi

if [ -z "$DOCKER_USERNAME" ]; then
    echo -e "${RED}❌ Docker Hub username is required${NC}"
    exit 1
fi

IMAGE_NAME="$DOCKER_USERNAME/virtual-tryon-api"
VERSION="latest"

echo -e "${GREEN}📦 Building Docker image: $IMAGE_NAME:$VERSION${NC}"

# Build the Docker image
docker build -t "$IMAGE_NAME:$VERSION" .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Docker image built successfully!${NC}"
else
    echo -e "${RED}❌ Docker build failed${NC}"
    exit 1
fi

echo -e "${YELLOW}🔍 Image size:${NC}"
docker images "$IMAGE_NAME:$VERSION" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

echo ""
echo -e "${GREEN}🚀 Ready to deploy to Runpod!${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Push to Docker Hub (optional, for easier deployment):"
echo "   docker push $IMAGE_NAME:$VERSION"
echo ""
echo "2. Go to runpod.io and deploy with these settings:"
echo "   - Image: $IMAGE_NAME:$VERSION"
echo "   - Container Port: 8000"
echo "   - HTTP Port: 8000"
echo "   - GPU: RTX 3090/4090 or A100 (24GB+ VRAM recommended)"
echo ""
echo "3. Test your deployment:"
echo "   curl -X POST 'YOUR_RUNPOD_URL/tryon' \\"
echo "     -F 'person_image=@user_photo_male.png' \\"
echo "     -F 'prompt=professional photo of person wearing a blue suit' \\"
echo "     --output result.png"
echo ""
echo -e "${GREEN}📖 See RUNPOD_DEPLOY.md for detailed instructions${NC}" 