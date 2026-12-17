"""fin/tc/<frame>의 alpha를 fin/tc/<mask_from>의 alpha로 마스킹(두 alpha의 min). 설정: postprocess/mask-frame.json.
원본 frame은 fin/tc/.orig/<frame>에 한 번 백업하고 항상 거기서 다시 만든다(재실행 안전).
palette가 fin/tc를 다시 만들면 사라지므로 그 뒤 pack 전에 다시 실행한다.
실행: .venv/Scripts/python.exe output/gif-dr2/discord/dr2/generated/ring_well/scripts/mask_frame.py
"""
import json, os, shutil
import numpy as np
from PIL import Image

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(base, "postprocess", "mask-frame.json")))
tc = os.path.join(base, "fin", "tc")
orig = os.path.join(tc, ".orig", cfg["frame"])
if not os.path.isfile(orig):
    os.makedirs(os.path.dirname(orig), exist_ok=True)
    shutil.copy2(os.path.join(tc, cfg["frame"]), orig)
im = np.array(Image.open(orig).convert("RGBA"))
mask = np.array(Image.open(os.path.join(tc, cfg["mask_from"])).convert("RGBA"))[..., 3]
im[..., 3] = np.minimum(im[..., 3], mask)
im[im[..., 3] == 0, :3] = 0
Image.fromarray(im).save(os.path.join(tc, cfg["frame"]))
print(f"masked {cfg['frame']} by {cfg['mask_from']} alpha")
