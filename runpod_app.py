#!/usr/bin/env python3
"""
Virtual Try-On API - Optimized for Runpod deployment
"""
import os
import io
import logging
from PIL import Image
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import torch
from diffusers import StableDiffusionXLPipeline

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Virtual Try-On API",
    description="AI-powered virtual clothing try-on using Stable Diffusion XL",
    version="1.0.0"
)

# Add CORS middleware for web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipe = None

@app.on_event("startup")
async def startup():
    global pipe
    try:
        logger.info("Starting Virtual Try-On API...")
        logger.info(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            logger.info(f"GPU: {torch.cuda.get_device_name()}")
            logger.info(f"CUDA version: {torch.version.cuda}")
        
        logger.info("Loading Stable Diffusion XL model...")
        
        # Use float16 for GPU, float32 for CPU
        torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        device = "cuda" if torch.cuda.is_available() else "cpu"
        
        pipe = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            torch_dtype=torch_dtype,
            use_safetensors=True
        ).to(device)
        
        # Enable memory efficient attention
        try:
            pipe.enable_xformers_memory_efficient_attention()
            logger.info("✅ XFormers memory efficient attention enabled")
        except Exception as e:
            logger.warning(f"XFormers not available: {e}")
        
        # Enable CPU offload for better memory management
        if torch.cuda.is_available():
            try:
                pipe.enable_model_cpu_offload()
                logger.info("✅ Model CPU offload enabled")
            except Exception as e:
                logger.warning(f"CPU offload not available: {e}")
        
        logger.info("🚀 Virtual Try-On API ready!")
        
    except Exception as e:
        logger.error(f"Failed to initialize model: {e}")
        raise e

@app.get("/")
async def home():
    return {
        "status": "ready",
        "service": "Virtual Try-On API",
        "endpoints": {
            "health": "/health",
            "try_on": "/tryon"
        },
        "gpu_available": torch.cuda.is_available(),
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }

@app.get("/health")
async def health_check():
    if pipe is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    return {
        "status": "healthy",
        "model_loaded": pipe is not None,
        "gpu_available": torch.cuda.is_available(),
        "memory_usage": torch.cuda.memory_allocated() / 1024**3 if torch.cuda.is_available() else "N/A"
    }

@app.post("/tryon")
async def tryon(
    person_image: UploadFile = File(..., description="Person image for virtual try-on"),
    prompt: str = Form("professional photo of person wearing stylish clothing", description="Description of desired outfit/style")
):
    if pipe is None:
        raise HTTPException(status_code=503, detail="Model not ready")
    
    try:
        # Validate file type
        if not person_image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        logger.info(f"Processing try-on request with prompt: {prompt}")
        
        # Load and process person image
        image_data = await person_image.read()
        person_img = Image.open(io.BytesIO(image_data)).convert("RGB")
        
        # Resize image if too large (for memory management)
        max_size = 1024
        if max(person_img.size) > max_size:
            person_img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        logger.info(f"Input image size: {person_img.size}")
        
        # Generate result with optimized parameters
        with torch.autocast("cuda" if torch.cuda.is_available() else "cpu"):
            result = pipe(
                prompt=prompt,
                image=person_img,
                strength=0.7,
                num_inference_steps=20,
                guidance_scale=7.5,
                num_images_per_prompt=1
            )
        
        # Return image as stream
        buf = io.BytesIO()
        result.images[0].save(buf, format="PNG", optimize=True)
        buf.seek(0)
        
        logger.info("✅ Try-on generation completed successfully")
        
        return StreamingResponse(
            buf, 
            media_type="image/png",
            headers={"Content-Disposition": "inline; filename=tryon_result.png"}
        )
        
    except Exception as e:
        logger.error(f"Error during try-on generation: {e}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    
    # Get port from environment or use default
    port = int(os.environ.get("PORT", 8000))
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=port,
        log_level="info",
        access_log=True
    ) 