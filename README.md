# OOTDiffusion Local Setup

This repository provides a simple setup for running [OOTDiffusion](https://github.com/levihsu/OOTDiffusion) locally - a state-of-the-art virtual try-on model that can realistically place garments on people.

## 🚀 Quick Start

### Prerequisites

- Python 3.10
- Conda (Miniconda or Anaconda)
- CUDA-compatible GPU (recommended for faster inference)

### Option 1: Automated Setup (Recommended)

```bash
# Run the quick start script
./quick_start.sh
```

### Option 2: Manual Setup

```bash
# 1. Create and activate conda environment
conda create -n ootd python=3.10
conda activate ootd

# 2. Install PyTorch
pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2

# 3. Install requirements
pip install -r OOTDiffusion/requirements.txt

# 4. Download model checkpoints
python setup_ootd.py
```

## 🧪 Testing the Setup

```bash
# Test if everything is working
python test_ootd.py
```

## 💫 Running Virtual Try-On

### Basic Usage

```bash
cd OOTDiffusion/run

# Half-body virtual try-on (default)
python run_ootd.py \
  --model_path examples/model/01008_00.jpg \
  --cloth_path examples/garment/00055_00.jpg \
  --scale 2.0 \
  --sample 4
```

### Full-body Virtual Try-On

```bash
# Full-body with dress (category 2)
python run_ootd.py \
  --model_path examples/model/01008_00.jpg \
  --cloth_path examples/garment/00055_00.jpg \
  --model_type dc \
  --category 2 \
  --scale 2.0 \
  --sample 4
```

### Parameters

- `--model_path`: Path to person image
- `--cloth_path`: Path to garment image
- `--model_type`: `hd` (half-body) or `dc` (full-body)
- `--category`: Garment type (0=upperbody, 1=lowerbody, 2=dress)
- `--scale`: Guidance scale (higher = more garment-faithful)
- `--sample`: Number of output images to generate
- `--step`: Number of denoising steps (default: 20)
- `--seed`: Random seed for reproducible results

## 📁 Project Structure

```
virtual-tryon-api/
├── OOTDiffusion/           # Cloned repository
│   ├── run/                # Inference scripts
│   │   ├── examples/       # Sample images
│   │   └── run_ootd.py    # Main inference script
│   ├── ootd/              # Core model implementation
│   ├── checkpoints/       # Model weights (downloaded)
│   └── requirements.txt   # Dependencies
├── setup_ootd.py          # Downloads model checkpoints
├── test_ootd.py           # Tests the setup
├── quick_start.sh         # Automated setup script
└── README.md              # This file
```

## 🖼️ Example Images

The repository includes example images in:

- **Model images**: `OOTDiffusion/run/examples/model/`
- **Garment images**: `OOTDiffusion/run/examples/garment/`

Try different combinations to see the virtual try-on in action!

## 🔧 Troubleshooting

### Common Issues

1. **CUDA out of memory**: Reduce `--sample` or `--scale`
2. **Model not found**: Run `python setup_ootd.py` to download checkpoints
3. **Import errors**: Check if all dependencies are installed in the correct environment

### GPU Requirements

- **Minimum**: 8GB VRAM
- **Recommended**: 12GB+ VRAM
- **CPU-only**: Possible but very slow

### Performance Tips

- Use lower `--scale` values (1.5-2.0) for faster inference
- Reduce `--step` to 10-15 for quicker results
- Use `--sample 1` to generate single images

## 📚 Original Repository

This setup is based on the official [OOTDiffusion repository](https://github.com/levihsu/OOTDiffusion).

**Citation:**

```bibtex
@article{xu2024ootdiffusion,
  title={OOTDiffusion: Outfitting Fusion based Latent Diffusion for Controllable Virtual Try-on},
  author={Xu, Yuhao and Gu, Tao and Chen, Weifeng and Chen, Chengcai},
  journal={arXiv preprint arXiv:2403.01779},
  year={2024}
}
```

## 🎯 Next Steps

1. **Try different examples**: Experiment with various model and garment combinations
2. **Use your own images**: Replace example images with your own photos
3. **Tune parameters**: Adjust `--scale`, `--step`, and `--sample` for different results
4. **Build an API**: Extend this setup to create a web service

## 🆘 Support

If you encounter issues:

1. Check the [original repository issues](https://github.com/levihsu/OOTDiffusion/issues)
2. Ensure your GPU has sufficient VRAM
3. Verify all dependencies are correctly installed
