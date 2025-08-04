#!/usr/bin/env python3
"""
Minimal Virtual Try-On API - Just the essentials
"""
import io
from PIL import Image
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import StreamingResponse
import torch
from diffusers import StableDiffusionXLPipeline

app = FastAPI(title="Virtual Try-On")
pipe = None

@app.on_event("startup")
async def startup():
    global pipe
    print("Loading model...")
    pipe = StableDiffusionXLPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16
    ).to("cuda" if torch.cuda.is_available() else "cpu")
    
    # Try to enable xformers if available, but don't fail if not
    try:
        pipe.enable_xformers_memory_efficient_attention()
        print("Xformers enabled")
    except Exception as e:
        print(f"Xformers not available: {e}")
    
    print("Ready!")

@app.get("/")
async def home():
    return {"status": "ready", "endpoints": ["/tryon"]}

@app.post("/tryon")
async def tryon(
    person_image: UploadFile = File(...),
    prompt: str = Form("professional photo of person")
):
    # Load person image
    person_img = Image.open(io.BytesIO(await person_image.read())).convert("RGB")
    
    # Generate result
    result = pipe(prompt, image=person_img, strength=0.7, num_inference_steps=20)
    
    # Return image
    buf = io.BytesIO()
    result.images[0].save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 