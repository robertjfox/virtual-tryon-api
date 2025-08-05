#!/usr/bin/env python3
"""
Setup script for OOTDiffusion - downloads required model checkpoints
"""

import os
import subprocess
import sys
from pathlib import Path
import requests
from tqdm import tqdm

def download_file(url, filepath):
    """Download a file with progress bar"""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    with open(filepath, 'wb') as file, tqdm(
        desc=filepath.name,
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for chunk in response.iter_content(chunk_size=8192):
            size = file.write(chunk)
            bar.update(size)

def setup_checkpoints():
    """Download required model checkpoints"""
    
    # Create checkpoints directory
    checkpoint_dir = Path("OOTDiffusion/checkpoints")
    checkpoint_dir.mkdir(exist_ok=True)
    
    print("Setting up OOTDiffusion checkpoints...")
    
    # We'll use smaller/faster models for testing
    models_to_download = [
        {
            "name": "CLIP ViT-L/14",
            "repo": "openai/clip-vit-large-patch14",
            "files": ["config.json", "pytorch_model.bin"]
        }
    ]
    
    print("\n📦 Installing huggingface_hub for model downloads...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "huggingface_hub"], check=True)
    except subprocess.CalledProcessError:
        print("❌ Failed to install huggingface_hub")
        return False
        
    from huggingface_hub import snapshot_download
    
    # Download CLIP model
    print("\n📥 Downloading CLIP model...")
    try:
        snapshot_download(
            repo_id="openai/clip-vit-large-patch14",
            local_dir=checkpoint_dir / "clip-vit-large-patch14",
            local_dir_use_symlinks=False
        )
        print("✅ CLIP model downloaded successfully")
    except Exception as e:
        print(f"❌ Failed to download CLIP model: {e}")
        
    # Download OOTDiffusion checkpoints
    print("\n📥 Downloading OOTDiffusion checkpoints...")
    try:
        snapshot_download(
            repo_id="levihsu/OOTDiffusion", 
            local_dir=checkpoint_dir / "ootd",
            local_dir_use_symlinks=False
        )
        print("✅ OOTDiffusion checkpoints downloaded successfully")
    except Exception as e:
        print(f"❌ Failed to download OOTDiffusion checkpoints: {e}")
    
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    # Install PyTorch first
    print("Installing PyTorch...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", 
            "torch==2.0.1", "torchvision==0.15.2", "torchaudio==2.0.2",
            "--index-url", "https://download.pytorch.org/whl/cu118"
        ], check=True)
        print("✅ PyTorch installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install PyTorch")
        return False
    
    # Install other requirements
    print("Installing other requirements...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "OOTDiffusion/requirements.txt"
        ], check=True)
        print("✅ Requirements installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        return False
        
    return True

def create_test_script():
    """Create a simple test script"""
    test_script = """#!/usr/bin/env python3
'''
Simple test script for OOTDiffusion
'''

import os
import sys
from pathlib import Path

# Add the OOTDiffusion directory to Python path
ootd_path = Path(__file__).parent / "OOTDiffusion"
sys.path.insert(0, str(ootd_path))

def test_imports():
    '''Test if all required modules can be imported'''
    print("🧪 Testing imports...")
    
    try:
        import torch
        print(f"✅ PyTorch {torch.__version__}")
    except ImportError as e:
        print(f"❌ PyTorch import failed: {e}")
        return False
        
    try:
        import diffusers
        print(f"✅ Diffusers {diffusers.__version__}")
    except ImportError as e:
        print(f"❌ Diffusers import failed: {e}")
        return False
        
    try:
        from transformers import CLIPModel
        print("✅ Transformers CLIP model")
    except ImportError as e:
        print(f"❌ Transformers import failed: {e}")
        return False
        
    return True

def test_checkpoints():
    '''Test if checkpoints are available'''
    print("\\n🔍 Checking checkpoints...")
    
    checkpoint_dir = Path("OOTDiffusion/checkpoints")
    
    # Check CLIP
    clip_dir = checkpoint_dir / "clip-vit-large-patch14"
    if clip_dir.exists():
        print("✅ CLIP checkpoint found")
    else:
        print("❌ CLIP checkpoint missing")
        return False
        
    # Check OOTDiffusion checkpoints
    ootd_dir = checkpoint_dir / "ootd"
    if ootd_dir.exists():
        print("✅ OOTDiffusion checkpoints found")
    else:
        print("❌ OOTDiffusion checkpoints missing")
        return False
        
    return True

def list_example_images():
    '''List available example images'''
    print("\\n📸 Available example images:")
    
    model_dir = Path("OOTDiffusion/run/examples/model")
    garment_dir = Path("OOTDiffusion/run/examples/garment")
    
    if model_dir.exists():
        model_images = list(model_dir.glob("*.jpg"))[:5]  # Show first 5
        print("Model images:")
        for img in model_images:
            print(f"  - {img.name}")
            
    if garment_dir.exists():
        garment_images = list(garment_dir.glob("*.jpg"))[:5]  # Show first 5
        print("Garment images:")
        for img in garment_images:
            print(f"  - {img.name}")

def main():
    print("🚀 Testing OOTDiffusion setup...")
    
    if not test_imports():
        print("\\n❌ Import test failed")
        return
        
    if not test_checkpoints():
        print("\\n❌ Checkpoint test failed")
        return
        
    list_example_images()
    
    print("\\n✅ Setup test completed successfully!")
    print("\\n📝 To run inference:")
    print("cd OOTDiffusion/run")
    print("python run_ootd.py --model_path examples/model/01008_00.jpg --cloth_path examples/garment/00055_00.jpg")

if __name__ == "__main__":
    main()
"""
    
    with open("test_ootd.py", "w") as f:
        f.write(test_script)
    
    print("✅ Test script created: test_ootd.py")

def main():
    print("🚀 Setting up OOTDiffusion...")
    
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        return
        
    if not setup_checkpoints():
        print("❌ Failed to setup checkpoints")
        return
        
    create_test_script()
    
    print("\n✅ Setup completed!")
    print("\n📝 Next steps:")
    print("1. Run: python test_ootd.py")
    print("2. If test passes, try: cd OOTDiffusion/run && python run_ootd.py --model_path examples/model/01008_00.jpg --cloth_path examples/garment/00055_00.jpg")

if __name__ == "__main__":
    main() 