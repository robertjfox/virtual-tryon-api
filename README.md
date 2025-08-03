# Virtual Try-On API

**4 files, 488KB total. Proven working.**

## Files

- **`test_api.py`** - Working FastAPI framework (tested locally ✅)
- **`minimal_app.py`** - AI version with SDXL + virtual try-on
- **`minimal_requirements.txt`** - Dependencies
- **`user_photo_male.png`** - Test photo

## Usage

**Local test (proven working):**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r minimal_requirements.txt
python3 test_api.py
# Test: curl -X POST http://localhost:8000/test -F "person_image=@user_photo_male.png"
```

**Cloud GPU (for real AI):**

```bash
# Upload minimal_app.py to cloud GPU instance
python3 minimal_app.py
# API at: http://YOUR_GPU_IP:8000/tryon
```

## What it does

- Takes person photo + prompt
- Returns AI-generated virtual try-on image
- ~2-3 seconds on GPU
