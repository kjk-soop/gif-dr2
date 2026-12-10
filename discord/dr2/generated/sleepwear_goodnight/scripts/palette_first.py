"""One-off for dr2/sleepwear_goodnight: palette (21-24) BEFORE cutout.
clip -> brighten -> resize(opaque) -> 21/22/23/24 -> cutout on the flat/indexed frames.
Writes 20_palette/<item>/{tc,ic}; then run s90_pack --force.
Run from repo root: python3 output/discord/dr2/10_postprocess/.step/12_cutout/sleepwear_goodnight/palette_first.py"""
import os
os.environ["PIPELINE_ROOT"] = "output/discord/dr2"
import sys
sys.path.insert(0, ".")
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, label

from src.common import paths
from src.common.config import load_effective_config_at, load_run_config_at
from src.common.frames import reset_frames_dir
from src.common.paths import group_final_dir, micro_stage_config_path
from src.imaging.color import rgb_to_lab
from src.steps.s11_clip import clip_frames
from src.steps.s13_brighten import brighten_frame
from src.steps.s14_resize import resize_frames
from src.steps.s21_spatial_smooth import spatial_chain_smooth
from src.steps.s22_frame_merge import merge_frame
from src.steps.s23_global_palette import pooled_merge_map, apply_merge_map
from src.steps.s24_indexed_palette import build_palette, quantize_indexed, _save_indexed

ITEM = "sleepwear_goodnight"
CROP = (15, 0, 945, 930)  # all frames, 960 -> 930 square: 15px off left and right, 30px off the bottom (user request)
KEY_DELTA_E = 5.0  # bg = flat colors within this dE of the border's dominant color; print is dE~10 away

first, last = load_run_config_at(micro_stage_config_path("10_postprocess", "11_clip", ITEM))["range"]
frames = clip_frames(os.path.join(paths.VIDEOS_ROOT, "00_resource", "02_video", ITEM, "frame"), first, last)
bc = load_effective_config_at("10_postprocess", "13_brighten", ITEM)
frames = [(n, Image.fromarray(brighten_frame(np.array(im.convert("RGBA").crop(CROP)), bc["brighten_factor"],
                                             bc.get("gamma", 1.0), bc.get("saturation", 1.0),
                                             bc.get("highlight_lift", 0.0)), "RGBA")) for n, im in frames]
rc = load_effective_config_at("10_postprocess", "14_resize", ITEM)
frames = resize_frames(frames, rc["resize_size"], rc.get("frame_count", 1000000))
frames = [(n, np.array(im.convert("RGBA"))) for n, im in frames]

G = "20_palette"
sc = load_effective_config_at(G, "21_spatial-smooth", ITEM)
frames = [(n, np.dstack([spatial_chain_smooth(a[:, :, :3], sc["spatial_window_size"], sc["spatial_edge_delta_e"], sc["spatial_total_delta_e"]), a[:, :, 3]])) for n, a in frames]
mc = load_effective_config_at(G, "22_frame-merge", ITEM)
frames = [(n, merge_frame(a, mc["chain_merge_edge_delta_e"], mc["chain_merge_total_delta_e"])) for n, a in frames]
gc = load_effective_config_at(G, "23_global-palette", ITEM)
mm = pooled_merge_map([a for _, a in frames], gc["chain_merge_edge_delta_e"], gc["chain_merge_total_delta_e"])
frames = [(n, apply_merge_map(a, mm)) for n, a in frames]  # tc (all opaque)

ic = load_effective_config_at(G, "24_indexed-palette", ITEM)
rgbs = [a for _, a in frames]
bin_data, palette, cluster = build_palette(rgbs, ic.get("target_colors", 255), ic.get("sqrt_weighted", False))
idx_frames, palette, tidx = quantize_indexed(rgbs, bin_data, palette, cluster, ic.get("tie_margin", 2.0),
                                             ic.get("min_neighbor_agree", 2), ic.get("min_alpha_island_ratio", 0.01))

def bg_mask(idx: np.ndarray) -> np.ndarray:
    """Border-connected pixels whose palette color is within KEY_DELTA_E of the border's dominant palette color."""
    border = np.concatenate([idx[0], idx[-1], idx[:, 0], idx[:, -1]])
    key = np.bincount(border).argmax()
    lab = rgb_to_lab(palette.astype(np.uint8).reshape(1, -1, 3))[0]
    near = np.linalg.norm(lab - lab[key], axis=1) <= KEY_DELTA_E
    cand = near[idx]
    lbl, _ = label(cand)
    b = set(lbl[0]) | set(lbl[-1]) | set(lbl[:, 0]) | set(lbl[:, -1])
    b.discard(0)
    return np.isin(lbl, list(b))

def eat_green_fringe(m: np.ndarray, rgb: np.ndarray, passes: int = 4) -> np.ndarray:
    """Grow bg into antialiased edge pixels that are still key-green dominant (G-R>=20, G-B>=14).
    Chest print (G-R~16) and hood (G-R<10) stay. Grows only from the existing mask, up to `passes` px."""
    r, g, b = (rgb[:, :, i].astype(int) for i in range(3))
    green = (g - r >= 20) & (g - b >= 14)
    for _ in range(passes):
        grow = green & ~m & binary_dilation(m)
        if not grow.any():
            break
        m = m | grow
    return m

def drop_enclosed_key_green(m: np.ndarray, rgb: np.ndarray) -> np.ndarray:
    """Key-green (G-R>=30, G-B>=22; key ~G-R 42, print ~16) anywhere is leftover bg: pockets cut off from the
    border by a 1px ridge (between arm/body, bottom corners). Then drop tiny opaque islands (<200px)."""
    r, g, b = (rgb[:, :, i].astype(int) for i in range(3))
    # bluish-green (B>=R-2, G>=85; dark outline/eye pixels excluded) is key family; design greens are yellowish (B<R), so blended pockets are caught too
    m = m | ((g - r >= 30) & (g - b >= 22)) | ((b >= r - 2) & (g - r >= 12) & (g >= 85))
    lbl, n = label(~m, structure=np.ones((3, 3)))
    sizes = np.bincount(lbl.ravel(), minlength=n + 1)
    small = (sizes < 200)[lbl] & ~m
    return m | small

tc_dir = os.path.join(group_final_dir(G, ITEM), "tc")
ic_dir = os.path.join(group_final_dir(G, ITEM), "ic")
for d in (tc_dir, ic_dir):
    os.makedirs(d, exist_ok=True)
    reset_frames_dir(d)
for (n, a), idx in zip(frames, idx_frames):
    m = eat_green_fringe(drop_enclosed_key_green(bg_mask(idx), a[:, :, :3]), a[:, :, :3])
    m = drop_enclosed_key_green(m, a[:, :, :3])
    a = a.copy(); a[m, 3] = 0; a[m, :3] = 0
    Image.fromarray(a, "RGBA").save(os.path.join(tc_dir, n))
    idx = idx.copy(); idx[m] = tidx
    _save_indexed(idx, palette, tidx, os.path.join(ic_dir, n))
print(f"{ITEM}: palette-first done ({len(frames)} frames, {len(palette)} palette entries)")
