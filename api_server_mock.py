#!/usr/bin/env python3
"""
Mock FastAPI server for OOTDiffusion - for testing without inference
Provides the same API endpoints but returns mock results
"""

import os
import sys
import asyncio
import base64
import io
import time
import random
from pathlib import Path
from typing import Optional, Dict, Any
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from PIL import Image

app = FastAPI(
    title="OOTDiffusion API (Mock)",
    description="Virtual Try-On using Diffusion Models - Mock Version for Testing",
    version="1.0.0-mock"
)

# Enable CORS for web interfaces
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock global state
models_loaded = True  # Always true in mock mode
startup_time = time.time()

def create_mock_result_image():
    """Create a simple mock result image"""
    # Create a simple colored rectangle as mock result
    img = Image.new('RGB', (768, 1024), color=(100, 150, 200))
    
    # Add some text to indicate it's a mock
    try:
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        
        # Try to use default font
        try:
            font = ImageFont.load_default()
        except:
            font = None
            
        text = "MOCK RESULT\nOOTDiffusion Test\nNo Inference"
        
        # Calculate text position (roughly centered)
        bbox = draw.textbbox((0, 0), text, font=font) if font else (0, 0, 200, 100)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (768 - text_width) // 2
        y = (1024 - text_height) // 2
        
        draw.text((x, y), text, fill=(255, 255, 255), font=font)
        
    except Exception:
        # If drawing fails, just return the plain colored image
        pass
    
    return img

@app.on_event("startup")
async def startup_event():
    """Mock startup - no actual model loading"""
    print("🎭 Mock API starting up...")
    print("✅ Mock models 'loaded' successfully!")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "OOTDiffusion Virtual Try-On API (Mock Version)",
        "version": "1.0.0-mock",
        "status": "ready",
        "mode": "mock",
        "note": "This is a mock API for testing - no actual inference is performed",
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
        "gpu_available": False,  # Always false in mock mode
        "mode": "mock",
        "uptime": time.time() - startup_time
    }

@app.get("/status")
async def get_status():
    """Get detailed status information"""
    import torch
    
    return {
        "models_loaded": models_loaded,
        "gpu_available": False,
        "mode": "mock",
        "pytorch_version": torch.__version__,
        "uptime": time.time() - startup_time,
        "api_calls_made": random.randint(0, 100),  # Mock counter
        "note": "This is a mock API - no actual models are loaded"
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
    Mock virtual try-on endpoint
    
    Returns mock results without actual inference
    """
    
    print(f"🎭 Mock inference request:")
    print(f"   Model image: {model_image.filename}")
    print(f"   Garment image: {garment_image.filename}")
    print(f"   Parameters: category={category}, scale={scale}, steps={steps}")
    
    try:
        # Read and validate images (to test file upload)
        model_img_data = await model_image.read()
        garment_img_data = await garment_image.read()
        
        # Verify they're valid images
        model_img = Image.open(io.BytesIO(model_img_data)).convert('RGB')
        garment_img = Image.open(io.BytesIO(garment_img_data)).convert('RGB')
        
        print(f"   Model image size: {model_img.size}")
        print(f"   Garment image size: {garment_img.size}")
        
        # Simulate processing time
        processing_time = random.uniform(0.5, 2.0)  # 0.5-2 seconds
        await asyncio.sleep(processing_time)
        
        # Create mock result images
        result_images = []
        for i in range(samples):
            mock_img = create_mock_result_image()
            
            # Convert to base64
            buffer = io.BytesIO()
            mock_img.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            result_images.append(img_str)
        
        print(f"   ✅ Mock inference completed in {processing_time:.1f}s")
        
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
            },
            "processing_time": processing_time,
            "mode": "mock",
            "note": "This is a mock result - no actual virtual try-on was performed"
        }
        
    except Exception as e:
        print(f"❌ Mock inference failed: {e}")
        raise HTTPException(status_code=500, detail=f"Mock inference failed: {str(e)}")

@app.post("/try-on-url")
async def virtual_try_on_url(request: Dict[str, Any]):
    """Mock virtual try-on with image URLs"""
    
    print(f"🎭 Mock URL-based inference request: {request}")
    
    # Simulate processing
    await asyncio.sleep(1.0)
    
    return {
        "success": True,
        "message": "Mock URL endpoint - would process URLs in real implementation",
        "received_request": request,
        "mode": "mock"
    }

@app.get("/test")
async def test_endpoint():
    """Test endpoint for verifying API is working"""
    return {
        "message": "Test endpoint working!",
        "timestamp": time.time(),
        "mode": "mock"
    }

if __name__ == "__main__":
    # Get port from environment or default to 8000
    port = int(os.getenv("PORT", 8000))
    
    print(f"🎭 Starting OOTDiffusion Mock API server on port {port}")
    print("   This is a MOCK version for testing - no actual inference will be performed")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    ) 