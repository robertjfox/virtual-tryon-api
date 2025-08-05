#!/usr/bin/env python3
"""
Test client for OOTDiffusion API
Demonstrates how to use the virtual try-on service
"""

import requests
import base64
import json
import time
from pathlib import Path
from PIL import Image
import io

class OOTDiffusionClient:
    def __init__(self, base_url="http://localhost:8000"):
        """
        Initialize the client
        
        Args:
            base_url: API endpoint URL
        """
        self.base_url = base_url.rstrip('/')
        
    def health_check(self):
        """Check if the API is healthy"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, str(e)
    
    def get_status(self):
        """Get detailed status information"""
        try:
            response = requests.get(f"{self.base_url}/status", timeout=10)
            return response.status_code == 200, response.json()
        except Exception as e:
            return False, str(e)
    
    def virtual_try_on(self, model_image_path, garment_image_path, **kwargs):
        """
        Perform virtual try-on
        
        Args:
            model_image_path: Path to person image
            garment_image_path: Path to garment image
            **kwargs: Additional parameters (category, scale, steps, etc.)
        
        Returns:
            Success status and response data
        """
        try:
            # Prepare files
            with open(model_image_path, 'rb') as model_file, \
                 open(garment_image_path, 'rb') as garment_file:
                
                files = {
                    'model_image': model_file,
                    'garment_image': garment_file
                }
                
                # Default parameters
                data = {
                    'category': kwargs.get('category', 0),
                    'scale': kwargs.get('scale', 2.0),
                    'steps': kwargs.get('steps', 20),
                    'samples': kwargs.get('samples', 1),
                    'seed': kwargs.get('seed', -1),
                    'model_type': kwargs.get('model_type', 'hd')
                }
                
                print(f"🚀 Sending request with parameters: {data}")
                start_time = time.time()
                
                response = requests.post(
                    f"{self.base_url}/try-on",
                    files=files,
                    data=data,
                    timeout=300  # 5 minutes timeout
                )
                
                end_time = time.time()
                print(f"⏱️ Request completed in {end_time - start_time:.1f} seconds")
                
                if response.status_code == 200:
                    return True, response.json()
                else:
                    return False, {
                        'error': f"HTTP {response.status_code}",
                        'details': response.text
                    }
                    
        except Exception as e:
            return False, {'error': str(e)}
    
    def save_result_images(self, response_data, output_dir="outputs"):
        """
        Save result images from API response
        
        Args:
            response_data: Response from virtual_try_on
            output_dir: Directory to save images
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        saved_files = []
        
        if 'images' in response_data:
            for i, img_b64 in enumerate(response_data['images']):
                # Decode base64 image
                img_data = base64.b64decode(img_b64)
                img = Image.open(io.BytesIO(img_data))
                
                # Save image
                filename = f"result_{int(time.time())}_{i}.png"
                filepath = output_path / filename
                img.save(filepath)
                saved_files.append(filepath)
                print(f"💾 Saved: {filepath}")
        
        return saved_files

def test_with_example_images():
    """Test using example images from the OOTDiffusion repository"""
    
    client = OOTDiffusionClient()
    
    # Check if API is available
    print("🔍 Checking API health...")
    healthy, health_data = client.health_check()
    if not healthy:
        print(f"❌ API not available: {health_data}")
        return False
    
    print(f"✅ API is healthy: {health_data}")
    
    # Get status
    print("\n📊 Getting API status...")
    status_ok, status_data = client.get_status()
    if status_ok:
        print(f"📋 Status: {json.dumps(status_data, indent=2)}")
    
    # Find example images
    examples_dir = Path("OOTDiffusion/run/examples")
    if not examples_dir.exists():
        print("❌ Example images not found. Make sure OOTDiffusion is properly set up.")
        return False
    
    model_images = list((examples_dir / "model").glob("*.jpg"))
    garment_images = list((examples_dir / "garment").glob("*.jpg"))
    
    if not model_images or not garment_images:
        print("❌ No example images found")
        return False
    
    # Use first available images
    model_image = model_images[0]
    garment_image = garment_images[0]
    
    print(f"\n🖼️ Using images:")
    print(f"  Model: {model_image.name}")
    print(f"  Garment: {garment_image.name}")
    
    # Test virtual try-on
    print("\n🎨 Starting virtual try-on...")
    success, result = client.virtual_try_on(
        model_image_path=model_image,
        garment_image_path=garment_image,
        category=0,  # upperbody
        scale=2.0,
        steps=10,    # Faster for testing
        samples=1
    )
    
    if success:
        print("✅ Virtual try-on successful!")
        print(f"📊 Generated {result.get('count', 0)} image(s)")
        
        # Save result images
        saved_files = client.save_result_images(result)
        print(f"💾 Saved {len(saved_files)} result image(s)")
        
        return True
    else:
        print(f"❌ Virtual try-on failed: {result}")
        return False

def test_with_custom_images(model_path, garment_path):
    """Test with custom image paths"""
    
    client = OOTDiffusionClient()
    
    # Verify files exist
    if not Path(model_path).exists():
        print(f"❌ Model image not found: {model_path}")
        return False
        
    if not Path(garment_path).exists():
        print(f"❌ Garment image not found: {garment_path}")
        return False
    
    print(f"🖼️ Using custom images:")
    print(f"  Model: {model_path}")
    print(f"  Garment: {garment_path}")
    
    # Test virtual try-on
    success, result = client.virtual_try_on(
        model_image_path=model_path,
        garment_image_path=garment_path,
        category=0,
        scale=2.0,
        steps=20,
        samples=1
    )
    
    if success:
        print("✅ Virtual try-on successful!")
        saved_files = client.save_result_images(result)
        print(f"💾 Saved {len(saved_files)} result image(s)")
        return True
    else:
        print(f"❌ Virtual try-on failed: {result}")
        return False

def benchmark_api(num_requests=3):
    """Benchmark the API performance"""
    
    client = OOTDiffusionClient()
    
    # Check if API is available
    healthy, _ = client.health_check()
    if not healthy:
        print("❌ API not available for benchmarking")
        return
    
    # Find example images
    examples_dir = Path("OOTDiffusion/run/examples")
    if not examples_dir.exists():
        print("❌ Example images not found for benchmarking")
        return
    
    model_images = list((examples_dir / "model").glob("*.jpg"))
    garment_images = list((examples_dir / "garment").glob("*.jpg"))
    
    if not model_images or not garment_images:
        print("❌ No example images found for benchmarking")
        return
    
    print(f"🏃 Running benchmark with {num_requests} requests...")
    
    times = []
    for i in range(num_requests):
        print(f"\n📊 Request {i+1}/{num_requests}")
        
        # Use different images for variety
        model_img = model_images[i % len(model_images)]
        garment_img = garment_images[i % len(garment_images)]
        
        start_time = time.time()
        success, _ = client.virtual_try_on(
            model_image_path=model_img,
            garment_image_path=garment_img,
            steps=10,  # Faster for benchmarking
            samples=1
        )
        end_time = time.time()
        
        if success:
            request_time = end_time - start_time
            times.append(request_time)
            print(f"✅ Completed in {request_time:.1f}s")
        else:
            print("❌ Request failed")
    
    if times:
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        print(f"\n📈 Benchmark Results:")
        print(f"  Successful requests: {len(times)}/{num_requests}")
        print(f"  Average time: {avg_time:.1f}s")
        print(f"  Min time: {min_time:.1f}s")
        print(f"  Max time: {max_time:.1f}s")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="OOTDiffusion API Test Client")
    parser.add_argument("--url", default="http://localhost:8000", 
                       help="API base URL")
    parser.add_argument("--model", help="Path to model image")
    parser.add_argument("--garment", help="Path to garment image")
    parser.add_argument("--benchmark", action="store_true",
                       help="Run performance benchmark")
    parser.add_argument("--requests", type=int, default=3,
                       help="Number of requests for benchmark")
    
    args = parser.parse_args()
    
    print("🧪 OOTDiffusion API Test Client")
    print("=" * 40)
    
    # Update client URL if provided
    global client
    client = OOTDiffusionClient(args.url)
    
    if args.benchmark:
        benchmark_api(args.requests)
    elif args.model and args.garment:
        test_with_custom_images(args.model, args.garment)
    else:
        test_with_example_images()

if __name__ == "__main__":
    main() 