#!/usr/bin/env python3
"""
Docker setup script for OOTDiffusion
Optimized for GPU cloud deployment
"""

import os
import sys
import argparse
import shutil
from pathlib import Path
from huggingface_hub import snapshot_download

def setup_models():
    """Download and organize model files for Docker deployment"""
    print("🐳 Setting up OOTDiffusion models for Docker...")
    
    # Create directories
    checkpoint_dir = Path("/app/OOTDiffusion/checkpoints")
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    print("📥 Downloading CLIP model...")
    try:
        snapshot_download(
            repo_id="openai/clip-vit-large-patch14",
            local_dir=checkpoint_dir / "clip-vit-large-patch14",
            local_dir_use_symlinks=False
        )
        print("✅ CLIP model downloaded")
    except Exception as e:
        print(f"❌ CLIP download failed: {e}")
        return False
    
    print("📥 Downloading OOTDiffusion checkpoints...")
    try:
        # Download to temporary location first
        temp_dir = checkpoint_dir / "temp_ootd"
        snapshot_download(
            repo_id="levihsu/OOTDiffusion",
            local_dir=temp_dir,
            local_dir_use_symlinks=False
        )
        
        # Organize the files
        organize_ootd_models(temp_dir, checkpoint_dir)
        
        # Clean up temp directory
        shutil.rmtree(temp_dir)
        
        print("✅ OOTDiffusion models organized")
    except Exception as e:
        print(f"❌ OOTDiffusion download failed: {e}")
        return False
    
    print("✅ All models ready for GPU inference!")
    return True

def organize_ootd_models(temp_dir, checkpoint_dir):
    """Organize downloaded models into expected structure"""
    
    # Copy main model files
    src_base = temp_dir / "checkpoints" / "ootd"
    dst_base = checkpoint_dir / "ootd"
    
    if src_base.exists():
        shutil.copytree(src_base, dst_base, dirs_exist_ok=True)
    
    # Set up human parsing models
    parsing_src = temp_dir / "checkpoints" / "humanparsing"
    parsing_dst = checkpoint_dir / "humanparsing"
    
    if parsing_src.exists():
        shutil.copytree(parsing_src, parsing_dst, dirs_exist_ok=True)
    
    # Set up OpenPose models
    openpose_src = temp_dir / "checkpoints" / "openpose"
    openpose_dst = checkpoint_dir / "openpose"
    
    if openpose_src.exists():
        shutil.copytree(openpose_src, openpose_dst, dirs_exist_ok=True)

def setup_basicsr_replacement():
    """Create basicsr replacement to avoid dependency issues"""
    
    basicsr_dir = Path("/app/OOTDiffusion/preprocess/openpose/basicsr")
    basicsr_dir.mkdir(parents=True, exist_ok=True)
    
    # Create __init__.py
    (basicsr_dir / "__init__.py").write_text("# Minimal basicsr replacement\n")
    
    # Create utils directory
    utils_dir = basicsr_dir / "utils"
    utils_dir.mkdir(exist_ok=True)
    (utils_dir / "__init__.py").write_text("# Minimal basicsr utils replacement\n")
    
    # Create download_util.py
    download_util = utils_dir / "download_util.py"
    download_util.write_text('''"""
Minimal replacement for basicsr download utilities
"""

def load_file_from_url(url, model_dir=None, **kwargs):
    """
    Minimal replacement - models should already exist
    """
    print(f"Note: Model should already exist in {model_dir}")
    return None
''')

def verify_gpu_setup():
    """Verify GPU is available and working"""
    try:
        import torch
        print(f"🔍 PyTorch version: {torch.__version__}")
        print(f"🔍 CUDA available: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            print(f"🔍 GPU device: {torch.cuda.get_device_name(0)}")
            print(f"🔍 GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
            return True
        else:
            print("⚠️  No GPU detected - will run on CPU")
            return False
            
    except Exception as e:
        print(f"❌ GPU verification failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Docker setup for OOTDiffusion")
    parser.add_argument("--download-models", action="store_true", 
                       help="Download model files")
    parser.add_argument("--verify-only", action="store_true",
                       help="Only verify setup without downloading")
    
    args = parser.parse_args()
    
    print("🐳 OOTDiffusion Docker Setup")
    print("=" * 40)
    
    # Always set up basicsr replacement
    setup_basicsr_replacement()
    print("✅ BasicSR replacement configured")
    
    # Verify GPU
    gpu_available = verify_gpu_setup()
    
    if args.verify_only:
        print("\n✅ Verification complete")
        return
    
    if args.download_models:
        if not setup_models():
            print("❌ Model setup failed")
            sys.exit(1)
    
    print("\n🎉 Docker setup complete!")
    if gpu_available:
        print("🚀 Ready for GPU inference")
    else:
        print("🐢 Will run on CPU (slower)")

if __name__ == "__main__":
    main() 