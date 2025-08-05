"""
Minimal replacement for basicsr download utilities
"""

def load_file_from_url(url, model_dir=None, **kwargs):
    """
    Minimal replacement - since we already have the files, this is a no-op
    """
    import os
    print(f"Note: Model should already exist in {model_dir}")
    return None
