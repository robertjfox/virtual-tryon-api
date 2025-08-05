#!/usr/bin/env python3
"""
Simple example script to run OOTDiffusion virtual try-on
"""

import os
import sys
import subprocess
from pathlib import Path

def run_ootd_example():
    """Run OOTDiffusion with example images"""
    
    print("🎨 Running OOTDiffusion Virtual Try-On Example")
    print("=" * 50)
    
    # Check if OOTDiffusion directory exists
    ootd_dir = Path("OOTDiffusion")
    if not ootd_dir.exists():
        print("❌ OOTDiffusion directory not found!")
        print("   Please run: git clone https://github.com/levihsu/OOTDiffusion")
        return False
    
    # Check example images
    model_image = ootd_dir / "run/examples/model/01008_00.jpg"
    garment_image = ootd_dir / "run/examples/garment/00055_00.jpg"
    
    if not model_image.exists():
        print(f"❌ Model image not found: {model_image}")
        return False
        
    if not garment_image.exists():
        print(f"❌ Garment image not found: {garment_image}")
        return False
    
    print(f"✅ Model image: {model_image.name}")
    print(f"✅ Garment image: {garment_image.name}")
    
    # Change to run directory
    run_dir = ootd_dir / "run"
    os.chdir(run_dir)
    
    # Create output directory
    output_dir = Path("images_output")
    output_dir.mkdir(exist_ok=True)
    
    print("\n🚀 Starting virtual try-on inference...")
    print("   This may take a few minutes...")
    
    # Run OOTDiffusion
    cmd = [
        sys.executable, "run_ootd.py",
        "--model_path", str(model_image.relative_to(run_dir)),
        "--cloth_path", str(garment_image.relative_to(run_dir)),
        "--scale", "2.0",
        "--sample", "1",  # Generate just 1 image for quick test
        "--step", "20"
    ]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Inference completed successfully!")
        
        # List output files
        output_files = list(output_dir.glob("out_*.png"))
        if output_files:
            print(f"\n📸 Generated {len(output_files)} output image(s):")
            for file in output_files:
                print(f"   - {file}")
        else:
            print("⚠️  No output images found")
            
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Inference failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def run_full_body_example():
    """Run full-body example with dress"""
    
    print("\n🎨 Running Full-Body Virtual Try-On Example")
    print("=" * 50)
    
    ootd_dir = Path("OOTDiffusion")
    run_dir = ootd_dir / "run"
    
    # Use different images for full-body
    model_image = ootd_dir / "run/examples/model/052767_0.jpg"
    garment_image = ootd_dir / "run/examples/garment/048769_1.jpg"  # This looks like a dress
    
    os.chdir(run_dir)
    
    cmd = [
        sys.executable, "run_ootd.py",
        "--model_path", str(model_image.relative_to(run_dir)),
        "--cloth_path", str(garment_image.relative_to(run_dir)),
        "--model_type", "dc",  # Full-body model
        "--category", "2",     # Dress category
        "--scale", "2.0",
        "--sample", "1",
        "--step", "20"
    ]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Full-body inference completed successfully!")
        
        # List output files
        output_dir = Path("images_output")
        output_files = list(output_dir.glob("out_dc_*.png"))
        if output_files:
            print(f"\n📸 Generated {len(output_files)} full-body output image(s):")
            for file in output_files:
                print(f"   - {file}")
                
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Full-body inference failed: {e}")
        return False

def main():
    """Main function"""
    
    print("🌟 OOTDiffusion Example Runner")
    print("This script will run virtual try-on with example images")
    print()
    
    # Go back to project root if we're in a subdirectory
    if Path.cwd().name == "run":
        os.chdir("..")
        
    # Run half-body example
    if run_ootd_example():
        print("\n" + "="*50)
        print("✅ Half-body virtual try-on completed!")
        
        # Ask if user wants to run full-body example
        response = input("\n🤔 Would you like to try full-body virtual try-on? (y/n): ")
        if response.lower().startswith('y'):
            run_full_body_example()
    
    print("\n🎉 Examples completed!")
    print("📁 Check the OOTDiffusion/run/images_output/ directory for results")
    print("💡 Try different model and garment combinations from the examples/ folder!")

if __name__ == "__main__":
    main() 