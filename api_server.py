#!/usr/bin/env python3
"""
FastAPI server for OOTDiffusion virtual try-on
Optimized for GPU cloud deployment
"""

import os
import sys
import asyncio
import base64
import io
import traceback
from pathlib import Path
from typing import Optional, Dict, Any
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from PIL import Image
import torch

# Add OOTDiffusion to path
sys.path.insert(0, str(Path("/app/OOTDiffusion").absolute()))

app = FastAPI(
    title="OOTDiffusion API",
    description="Virtual Try-On using Diffusion Models",
    version="1.0.0"
)

# Enable CORS for web interfaces
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models
models_loaded = False
ootd_model = None
openpose_model = None 
parsing_model = None

async def load_models():
    """Load OOTDiffusion models on startup"""
    global models_loaded, ootd_model, openpose_model, parsing_model
    
    if models_loaded:
        return
    
    try:
        print("🚀 Loading OOTDiffusion models...")
        
        # Import required modules
        from preprocess.openpose.run_openpose import OpenPose
        from preprocess.humanparsing.run_parsing import Parsing
        from ootd.inference_ootd_hd import OOTDiffusionHD
        from ootd.inference_ootd_dc import OOTDiffusionDC
        
        # Determine device
        device = 0 if torch.cuda.is_available() else -1
        print(f"🔧 Using device: {'GPU' if device >= 0 else 'CPU'}")
        
        # Load preprocessing models
        print("📥 Loading OpenPose...")
        openpose_model = OpenPose(device)
        
        print("📥 Loading Human Parsing...")
        parsing_model = Parsing(device)
        
        # Load main model (default to half-body)
        print("📥 Loading OOTDiffusion HD...")
        ootd_model = OOTDiffusionHD(device)
        
        models_loaded = True
        print("✅ All models loaded successfully!")
        
    except Exception as e:
        print(f"❌ Failed to load models: {e}")
        traceback.print_exc()
        raise e

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    try:
        # Run docker setup if needed
        if not Path("/app/OOTDiffusion/checkpoints/ootd/vae/config.json").exists():
            print("🔧 Running initial setup...")
            import subprocess
            result = subprocess.run([
                "python3", "/app/docker_setup.py", "--download-models"
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Setup failed: {result.stderr}")
                raise Exception("Model setup failed")
        
        await load_models()
    except Exception as e:
        print(f"❌ Startup failed: {e}")
        # Don't crash the server, but mark models as not loaded
        pass

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "OOTDiffusion Virtual Try-On API",
        "version": "1.0.0",
        "status": "ready" if models_loaded else "loading",
        "endpoints": {
            "health": "/health",
            "try-on": "/try-on",
            "try-on-url": "/try-on-url",
            "status": "/status"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "models_loaded": models_loaded,
        "gpu_available": torch.cuda.is_available()
    }

@app.get("/status")
async def get_status():
    """Get detailed status information"""
    gpu_info = {}
    if torch.cuda.is_available():
        gpu_info = {
            "device_name": torch.cuda.get_device_name(0),
            "memory_total": f"{torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB",
            "memory_allocated": f"{torch.cuda.memory_allocated(0) / 1e9:.1f} GB"
        }
    
    return {
        "models_loaded": models_loaded,
        "gpu_available": torch.cuda.is_available(),
        "gpu_info": gpu_info,
        "pytorch_version": torch.__version__
    }

@app.post("/try-on")
async def virtual_try_on(
    model_image: UploadFile = File(...),
    garment_image: UploadFile = File(...),
    category: int = Form(0),
    scale: float = Form(2.0),
    steps: int = Form(20),
    samples: int = Form(1),
    seed: int = Form(-1),
    model_type: str = Form("hd")
):
    """
    Virtual try-on endpoint
    
    - model_image: Person image file
    - garment_image: Clothing item image file  
    - category: 0=upperbody, 1=lowerbody, 2=dress
    - scale: Guidance scale (higher = more faithful to garment)
    - steps: Number of denoising steps
    - samples: Number of images to generate
    - seed: Random seed (-1 for random)
    - model_type: 'hd' for half-body, 'dc' for full-body
    """
    
    if not models_loaded:
        raise HTTPException(status_code=503, detail="Models not loaded yet")
    
    try:
        # Read and process images
        model_img_data = await model_image.read()
        garment_img_data = await garment_image.read()
        
        model_img = Image.open(io.BytesIO(model_img_data)).convert('RGB')
        garment_img = Image.open(io.BytesIO(garment_img_data)).convert('RGB')
        
        # Resize images
        model_img = model_img.resize((768, 1024))
        garment_img = garment_img.resize((768, 1024))
        
        # Run preprocessing
        from run.utils_ootd import get_mask_location
        
        keypoints = openpose_model(model_img.resize((384, 512)))
        model_parse, _ = parsing_model(model_img.resize((384, 512)))
        
        category_dict_utils = ['upper_body', 'lower_body', 'dresses']
        mask, mask_gray = get_mask_location(model_type, category_dict_utils[category], model_parse, keypoints)
        mask = mask.resize((768, 1024), Image.NEAREST)
        mask_gray = mask_gray.resize((768, 1024), Image.NEAREST)
        
        masked_vton_img = Image.composite(mask_gray, model_img, mask)
        
        # Run inference
        category_dict = ['upperbody', 'lowerbody', 'dress']
        
        images = ootd_model(
            model_type=model_type,
            category=category_dict[category],
            image_garm=garment_img,
            image_vton=masked_vton_img,
            mask=mask,
            image_ori=model_img,
            num_samples=samples,
            num_steps=steps,
            image_scale=scale,
            seed=seed,
        )
        
        # Convert images to base64
        result_images = []
        for i, img in enumerate(images):
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            result_images.append(img_str)
        
        return {
            "success": True,
            "images": result_images,
            "count": len(result_images),
            "parameters": {
                "category": category,
                "scale": scale,
                "steps": steps,
                "samples": samples,
                "seed": seed,
                "model_type": model_type
            }
        }
        
    except Exception as e:
        print(f"❌ Inference failed: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")

@app.post("/try-on-url")
async def virtual_try_on_url(
    request: Dict[str, Any]
):
    """
    Virtual try-on with image URLs
    
    Expected request format:
    {
        "model_image_url": "https://...",
        "garment_image_url": "https://...", 
        "category": 0,
        "scale": 2.0,
        "steps": 20,
        "samples": 1,
        "seed": -1,
        "model_type": "hd"
    }
    """
    
    if not models_loaded:
        raise HTTPException(status_code=503, detail="Models not loaded yet")
        
    try:
        import requests
        
        # Download images
        model_response = requests.get(request["model_image_url"])
        garment_response = requests.get(request["garment_image_url"])
        
        model_img = Image.open(io.BytesIO(model_response.content)).convert('RGB')
        garment_img = Image.open(io.BytesIO(garment_response.content)).convert('RGB')
        
        # Process similar to file upload endpoint
        # (implementation would be similar to above)
        
        return {"message": "URL endpoint not yet implemented"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"URL processing failed: {str(e)}")

if __name__ == "__main__":
    # Get port from environment or default to 8000
    port = int(os.getenv("PORT", 8000))
    
    print(f"🚀 Starting OOTDiffusion API server on port {port}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    ) 