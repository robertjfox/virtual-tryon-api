#!/usr/bin/env python3
"""
Super simple API test - no heavy models
"""
import io
from PIL import Image
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import StreamingResponse

app = FastAPI(title="Virtual Try-On Test")

@app.get("/")
async def home():
    return {"status": "ready", "message": "API is working!", "endpoints": ["/test"]}

@app.post("/test")
async def test_upload(
    person_image: UploadFile = File(...),
    prompt: str = Form("test prompt")
):
    # Just return the uploaded image back (proves file upload works)
    person_img_data = await person_image.read()
    
    # Convert to PIL and back to PNG to prove image processing works
    person_img = Image.open(io.BytesIO(person_img_data)).convert("RGB")
    
    buf = io.BytesIO()
    person_img.save(buf, format="PNG")
    buf.seek(0)
    
    return StreamingResponse(buf, media_type="image/png", headers={"X-Test": "success"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 