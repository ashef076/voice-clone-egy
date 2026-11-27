import os
from huggingface_hub import snapshot_download
base = os.path.dirname(os.path.abspath(__file__))
snapshot_download("KickItLikeShika/NileTTS-XTTS", local_dir=os.path.join(base, "nile_model"))
print("model downloaded")
