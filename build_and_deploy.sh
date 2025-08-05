#!/bin/bash

# OOTDiffusion Docker Build and Deploy Script
# Usage: ./build_and_deploy.sh [build|deploy|test|push]

set -e

# Configuration
IMAGE_NAME="ootdiffusion-gpu"
REGISTRY="your-registry.com"  # Change this to your registry
TAG="latest"
FULL_IMAGE="${REGISTRY}/${IMAGE_NAME}:${TAG}"
PORT=8000

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

echo_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

echo_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

echo_error() {
    echo -e "${RED}❌ $1${NC}"
}

check_docker() {
    if ! command -v docker &> /dev/null; then
        echo_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        echo_error "Docker daemon is not running"
        exit 1
    fi
    
    echo_success "Docker is available"
}

check_nvidia_docker() {
    if ! docker run --rm --gpus all nvidia/cuda:11.8-base nvidia-smi &> /dev/null; then
        echo_warning "NVIDIA Docker not available - GPU features will not work"
        return 1
    fi
    
    echo_success "NVIDIA Docker is available"
    return 0
}

build_image() {
    echo_info "Building Docker image..."
    
    # Check if Dockerfile exists
    if [ ! -f "Dockerfile" ]; then
        echo_error "Dockerfile not found"
        exit 1
    fi
    
    # Build the image
    docker build -t "${IMAGE_NAME}:${TAG}" .
    
    if [ $? -eq 0 ]; then
        echo_success "Image built successfully: ${IMAGE_NAME}:${TAG}"
    else
        echo_error "Image build failed"
        exit 1
    fi
}

test_image() {
    echo_info "Testing Docker image..."
    
    # Check if image exists
    if ! docker image inspect "${IMAGE_NAME}:${TAG}" &> /dev/null; then
        echo_error "Image ${IMAGE_NAME}:${TAG} not found. Build it first."
        exit 1
    fi
    
    # Stop existing container if running
    if docker ps -q -f name=ootd-test &> /dev/null; then
        echo_info "Stopping existing test container..."
        docker stop ootd-test &> /dev/null
        docker rm ootd-test &> /dev/null
    fi
    
    # Determine if we can use GPU
    gpu_args=""
    if check_nvidia_docker; then
        gpu_args="--gpus all"
    fi
    
    # Run container in background
    echo_info "Starting test container..."
    docker run -d --name ootd-test ${gpu_args} -p ${PORT}:8000 "${IMAGE_NAME}:${TAG}"
    
    # Wait for container to start
    echo_info "Waiting for container to start..."
    sleep 10
    
    # Test health endpoint
    for i in {1..30}; do
        if curl -s http://localhost:${PORT}/health &> /dev/null; then
            echo_success "Container is responding!"
            break
        fi
        echo_info "Waiting for container... (${i}/30)"
        sleep 2
    done
    
    # Show status
    echo_info "Container status:"
    curl -s http://localhost:${PORT}/health | python3 -m json.tool
    
    # Cleanup
    echo_info "Stopping test container..."
    docker stop ootd-test &> /dev/null
    docker rm ootd-test &> /dev/null
    
    echo_success "Test completed successfully"
}

push_image() {
    echo_info "Pushing image to registry..."
    
    # Tag for registry
    docker tag "${IMAGE_NAME}:${TAG}" "${FULL_IMAGE}"
    
    # Push to registry
    docker push "${FULL_IMAGE}"
    
    if [ $? -eq 0 ]; then
        echo_success "Image pushed successfully: ${FULL_IMAGE}"
    else
        echo_error "Image push failed"
        exit 1
    fi
}

deploy_local() {
    echo_info "Deploying locally with docker-compose..."
    
    if [ ! -f "docker-compose.yml" ]; then
        echo_error "docker-compose.yml not found"
        exit 1
    fi
    
    # Check if NVIDIA Docker is available
    if ! check_nvidia_docker; then
        echo_warning "Removing GPU requirements from docker-compose..."
        # Create a CPU-only version
        sed '/devices:/,+3d' docker-compose.yml > docker-compose-cpu.yml
        compose_file="docker-compose-cpu.yml"
    else
        compose_file="docker-compose.yml"
    fi
    
    # Deploy
    docker-compose -f ${compose_file} up -d
    
    echo_success "Deployed locally. Access at http://localhost:${PORT}"
    echo_info "View logs: docker-compose logs -f"
    echo_info "Stop: docker-compose down"
}

show_usage() {
    echo "Usage: $0 [build|test|push|deploy|all]"
    echo ""
    echo "Commands:"
    echo "  build   - Build the Docker image"
    echo "  test    - Test the built image locally"
    echo "  push    - Push image to registry"
    echo "  deploy  - Deploy locally with docker-compose"
    echo "  all     - Build, test, and deploy"
    echo ""
    echo "Environment variables:"
    echo "  REGISTRY - Docker registry (default: your-registry.com)"
    echo "  PORT     - Local port (default: 8000)"
}

main() {
    echo_info "OOTDiffusion Docker Build & Deploy"
    echo_info "================================="
    
    check_docker
    
    case "${1:-all}" in
        build)
            build_image
            ;;
        test)
            test_image
            ;;
        push)
            push_image
            ;;
        deploy)
            deploy_local
            ;;
        all)
            build_image
            test_image
            deploy_local
            ;;
        *)
            show_usage
            exit 1
            ;;
    esac
    
    echo_success "Operation completed successfully!"
}

# Run main function with all arguments
main "$@" 