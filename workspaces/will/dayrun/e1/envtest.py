# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "torch", "sam2", "segment-anything", "opencv-python-headless"]
# ///
import torch, sam2, segment_anything, os
print(torch.__version__, torch.cuda.is_available(), os.path.dirname(sam2.__file__))
ck = torch.load("/home/will/code/mic-hackathon/data/outside/models/micro-sam/vit_b_em_organelles_v1.pth", map_location="cpu", weights_only=False)
print(type(ck), list(ck.keys())[:5] if isinstance(ck, dict) else "")
if isinstance(ck, dict) and "model_state" in ck: print(list(ck["model_state"].keys())[:5])
e = torch.load("/home/will/code/mic-hackathon/data/outside/models/micro-sam/vit_b_em_organelles_v2_encoder.pt", map_location="cpu", weights_only=False); print(type(e), list(e.keys())[:3] if isinstance(e, dict) else "")
s = torch.load("/home/will/code/mic-hackathon/data/outside/models/sam2/sam2.1_hiera_base_plus.pt", map_location="cpu", weights_only=False); print(list(s.keys()))
print(os.listdir(os.path.join(os.path.dirname(sam2.__file__), "configs")))
