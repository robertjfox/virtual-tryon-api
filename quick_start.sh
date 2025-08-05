#!/bin/bash

# Quick start script for OOTDiffusion
# Based on official installation instructions

set -e  # Exit on any error

echo "🚀 OOTDiffusion Quick Start Setup"
echo "================================="

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ Conda not found. Please install Miniconda or Anaconda first."
    echo "   Download from: https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

echo "✅ Conda found"

# Create conda environment
echo "📦 Creating conda environment 'ootd' with Python 3.10..."
conda create -n ootd python=3.10 -y

echo "🔄 Activating conda environment..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate ootd

echo "📥 Installing PyTorch 2.0.1 with CUDA support..."
pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2

echo "📥 Installing OOTDiffusion requirements..."
pip install -r OOTDiffusion/requirements.txt

echo "📥 Installing additional dependencies..."
pip install huggingface_hub requests tqdm

echo "🔄 Running Python setup script..."
python setup_ootd.py

echo ""
echo "✅ Setup completed!"
echo ""
echo "📝 To use OOTDiffusion:"
echo "1. Activate environment: conda activate ootd"
echo "2. Test setup: python test_ootd.py"
echo "3. Run inference: cd OOTDiffusion/run && python run_ootd.py --model_path examples/model/01008_00.jpg --cloth_path examples/garment/00055_00.jpg"
echo ""
echo "📚 Available example images:"
echo "   Model images: OOTDiffusion/run/examples/model/"
echo "   Garment images: OOTDiffusion/run/examples/garment/" 