#!/usr/bin/env python3
"""
Lightweight verification script for OOTDiffusion setup
Tests that everything is configured correctly without heavy computation
"""

import sys
import os
from pathlib import Path
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

def test_python_packages():
    """Test that all required Python packages are available"""
    print("🧪 Testing Python packages...")
    
    required_packages = [
        ("torch", "PyTorch"),
        ("torchvision", "TorchVision"), 
        ("diffusers", "Diffusers"),
        ("transformers", "Transformers"),
        ("PIL", "Pillow"),
        ("cv2", "OpenCV"),
        ("numpy", "NumPy"),
        ("onnxruntime", "ONNX Runtime"),
        ("accelerate", "Accelerate")
    ]
    
    failed = []
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {name}")
        except ImportError as e:
            print(f"  ❌ {name}: {e}")
            failed.append(name)
    
    return len(failed) == 0

def test_model_files():
    """Test that all required model files exist"""
    print("\n📁 Testing model files...")
    
    base_path = Path("OOTDiffusion/checkpoints")
    
    required_files = [
        "clip-vit-large-patch14/config.json",
        "clip-vit-large-patch14/pytorch_model.bin",
        "ootd/vae/config.json",
        "ootd/ootd_hd/checkpoint-36000/unet_garm/config.json",
        "ootd/ootd_hd/checkpoint-36000/unet_vton/config.json",
        "humanparsing/parsing_atr.onnx",
        "openpose/ckpts/body_pose_model.pth"
    ]
    
    missing = []
    for file_path in required_files:
        full_path = base_path / file_path
        if full_path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} (missing)")
            missing.append(file_path)
    
    return len(missing) == 0

def test_example_images():
    """Test that example images exist"""
    print("\n🖼️  Testing example images...")
    
    examples_path = Path("OOTDiffusion/run/examples")
    
    if not examples_path.exists():
        print("  ❌ Examples directory not found")
        return False
    
    model_images = list((examples_path / "model").glob("*.jpg"))
    garment_images = list((examples_path / "garment").glob("*.jpg"))
    
    print(f"  ✅ Found {len(model_images)} model images")
    print(f"  ✅ Found {len(garment_images)} garment images")
    
    if len(model_images) > 0:
        print(f"  📝 Example model: {model_images[0].name}")
    if len(garment_images) > 0:
        print(f"  📝 Example garment: {garment_images[0].name}")
    
    return len(model_images) > 0 and len(garment_images) > 0

def test_basic_imports():
    """Test that OOTDiffusion modules can be imported without errors"""
    print("\n🔍 Testing basic imports (no inference)...")
    
    try:
        # Add OOTDiffusion to path
        sys.path.insert(0, str(Path("OOTDiffusion").absolute()))
        
        # Test basic PyTorch functionality
        import torch
        print(f"  ✅ PyTorch version: {torch.__version__}")
        print(f"  ✅ CUDA available: {torch.cuda.is_available()}")
        print(f"  ✅ MPS available: {torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False}")
        
        # Test diffusers
        from diffusers import AutoencoderKL
        print("  ✅ Diffusers AutoencoderKL import")
        
        # Test transformers
        from transformers import CLIPTokenizer
        print("  ✅ Transformers CLIP import")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def test_model_loading():
    """Test that models can be found (but not loaded to avoid heavy computation)"""
    print("\n🏗️  Testing model paths...")
    
    try:
        sys.path.insert(0, str(Path("OOTDiffusion").absolute()))
        
        # Check if the checkpoint paths exist
        vae_path = Path("OOTDiffusion/checkpoints/ootd")
        unet_path = Path("OOTDiffusion/checkpoints/ootd/ootd_hd/checkpoint-36000")
        
        if vae_path.exists():
            print("  ✅ VAE checkpoint path exists")
        else:
            print("  ❌ VAE checkpoint path missing")
            return False
            
        if unet_path.exists():
            print("  ✅ UNet checkpoint path exists") 
        else:
            print("  ❌ UNet checkpoint path missing")
            return False
            
        # Check CLIP model
        clip_path = Path("OOTDiffusion/checkpoints/clip-vit-large-patch14")
        if clip_path.exists():
            print("  ✅ CLIP model path exists")
        else:
            print("  ❌ CLIP model path missing")
            return False
            
        return True
        
    except Exception as e:
        print(f"  ❌ Model path test failed: {e}")
        return False

def show_usage_instructions():
    """Show how to use OOTDiffusion"""
    print("\n📝 Usage Instructions:")
    print("=" * 50)
    print("Once verified, you can run virtual try-on with:")
    print()
    print("1. Activate environment:")
    print("   source ootd_env/bin/activate")
    print()
    print("2. Go to run directory:")
    print("   cd OOTDiffusion/run")
    print()
    print("3. Run inference (will be slow on CPU):")
    print("   python run_ootd.py \\")
    print("     --model_path examples/model/01008_00.jpg \\")
    print("     --cloth_path examples/garment/00055_00.jpg \\")
    print("     --scale 1.5 \\")
    print("     --sample 1 \\")
    print("     --step 10 \\")
    print("     --gpu_id -1")
    print()
    print("💡 Tips for MacBook:")
    print("   - Use --step 10 for faster (lower quality) results")
    print("   - Use --sample 1 to generate only one image")
    print("   - Lower --scale to 1.5 for faster inference") 
    print("   - Expect 5-10 minutes on CPU for one image")

def main():
    """Main verification function"""
    print("🚀 OOTDiffusion Setup Verification")
    print("=" * 50)
    print("This will test your setup without heavy computation")
    print()
    
    tests = [
        test_python_packages,
        test_model_files, 
        test_example_images,
        test_basic_imports,
        test_model_loading
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("📊 Results:")
    print(f"   {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 SUCCESS! OOTDiffusion is properly set up!")
        print("   All dependencies and models are ready.")
        show_usage_instructions()
    else:
        print(f"\n⚠️  {total - passed} test(s) failed.")
        print("   Please check the error messages above.")
        
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 