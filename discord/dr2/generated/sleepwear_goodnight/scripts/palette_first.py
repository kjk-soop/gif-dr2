"""dr2/sleepwear_goodnight 전용: 팔레트(21-24)를 cutout보다 먼저 적용한다.

이 pose는 배경이 단색 키 그린이 아니라서 `cutout`(12)이 배경을 충분히 지우지 못한다. 그래서
crop → brighten → resize(전체 프레임, frame_count 없음) → spatial-smooth → frame-merge →
global-palette → indexed-palette 순으로 먼저 색을 정리한 뒤, 양자화된 인덱스 프레임에서
테두리 연결 키색 + 안티앨리어스 프린지 + 고립된 키그린 포켓을 지워 배경을 투명하게 만든다.
따라서 이 pose는 `src.steps.s20_palette`(palette) 대신 이 스크립트로 fin/tc, fin/ic를 만든다.

경로는 스크립트 위치 기준: <PIPELINE_ROOT>/generated/sleepwear_goodnight/scripts/palette_first.py.
현재 레이아웃 규칙을 그대로 따른다 - tc는 전체 프레임(001..193), ic는 clip 구간(043..193)만,
global-palette 병합 맵과 인덱스 팔레트는 clip 구간 프레임으로만 만든 뒤 전체에 적용한다.

실행 (repo 루트에서):
  python3 output/gif-dr2/discord/dr2/generated/sleepwear_goodnight/scripts/palette_first.py
  PIPELINE_ROOT=output/gif-dr2/discord/dr2 python3 -m src.steps.s90_pack --force sleepwear_goodnight
"""

import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = SCRIPT_DIR
while not os.path.isdir(os.path.join(REPO_ROOT, "src", "steps")):
    parent = os.path.dirname(REPO_ROOT)
    if parent == REPO_ROOT:
        raise SystemExit(f"[ERROR] cannot find repo root above {SCRIPT_DIR}")
    REPO_ROOT = parent
# 이 스크립트의 pose 폴더는 <PIPELINE_ROOT>/generated/<pose> - cwd와 무관하게 여기서 계산한다.
os.environ["PIPELINE_ROOT"] = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", ".."))
sys.path.insert(0, REPO_ROOT)

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, label

from src.common import paths
from src.common.frames import frame_names, reset_frames_dir, select_even
from src.imaging.color import rgb_to_lab
from src.steps.s11_clip import effective_config, select_clip_frames
from src.steps.s13_brighten import brighten_frame
from src.steps.s14_resize import resize_frames
from src.steps.s21_spatial_smooth import spatial_chain_smooth
from src.steps.s22_frame_merge import merge_frame
from src.steps.s23_global_palette import pooled_merge_map, prepare_merge_map, apply_prepared
from src.steps.s24_indexed_palette import apply_mode_filter, build_palette, quantize_indexed, _save_indexed

POSE = "sleepwear_goodnight"
CROP = (15, 0, 945, 930)  # 960 -> 930 square: 15px off left and right, 30px off the bottom (user request)
KEY_DELTA_E = 5.0  # bg = flat colors within this dE of the border's dominant color; print is dE~10 away


def bg_mask(idx: np.ndarray, palette: np.ndarray) -> np.ndarray:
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


def load_frames() -> list[tuple[str, np.ndarray]]:
    """원본 전체 프레임(crop→brighten→resize). clip 선택은 나중에 select_clip_frames가 한다."""
    source = paths.frame_dir(POSE, "video")
    names = frame_names(source)
    bc = effective_config(POSE, "brighten")
    frames = [
        (name, brighten_frame(np.array(Image.open(os.path.join(source, name)).convert("RGBA").crop(CROP)),
                              bc.get("brighten_factor", 1.0), bc.get("gamma", 1.0),
                              bc.get("saturation", 1.0), bc.get("highlight_lift", 0.0)))
        for name in names
    ]
    rc = effective_config(POSE, "resize")
    resized = resize_frames([(n, Image.fromarray(rgba, "RGBA")) for n, rgba in frames],
                            rc["resize_size"], None,
                            rc.get("keep_aspect", False), rc.get("resize_by", "height"))
    return [(name, np.array(image)) for name, image in resized]


def palette_steps(frames: list[tuple[str, np.ndarray]]) -> list[tuple[str, np.ndarray]]:
    """spatial-smooth→frame-merge→global-palette (병합 맵은 clip 구간 프레임으로만 풀링)."""
    sc = effective_config(POSE, "spatial-smooth")
    frames = [
        (name, np.dstack([
            spatial_chain_smooth(rgba[:, :, :3], sc["spatial_window_size"],
                                 sc["spatial_edge_delta_e"], sc["spatial_total_delta_e"]),
            rgba[:, :, 3],
        ]))
        for name, rgba in frames
    ]
    mc = effective_config(POSE, "frame-merge")
    frames = [(name, merge_frame(rgba, mc["chain_merge_edge_delta_e"], mc["chain_merge_total_delta_e"]))
              for name, rgba in frames]
    gc = effective_config(POSE, "global-palette")
    frame_count = effective_config(POSE, "resize").get("frame_count", 60)
    pool = select_clip_frames(POSE, frames, frame_count)
    sk, dst = prepare_merge_map(pooled_merge_map([rgba for _, rgba in pool],
                                                 gc["chain_merge_edge_delta_e"], gc["chain_merge_total_delta_e"]))
    return [(name, apply_prepared(rgba, sk, dst)) for name, rgba in frames]


def nearest_index(rgba: np.ndarray, keys: np.ndarray, mapping: np.ndarray, tidx: int) -> np.ndarray:
    """팔레트 밖(clip 범위 밖) 프레임의 인덱스: 픽셀 색과 가장 가까운 풀 키의 클러스터로 매핑.
    quantize_indexed의 기본 매핑(시간축 tie-break 없음)과 같은 규칙 - 이 프레임들은 배경 마스크
    계산에만 쓰인다."""
    h, w = rgba.shape[:2]
    pk = (rgba[:, :, 0].astype(np.int64) * 65536 + rgba[:, :, 1].astype(np.int64) * 256
          + rgba[:, :, 2].astype(np.int64))
    lookup = np.minimum(np.searchsorted(keys, pk.ravel()), len(keys) - 1)
    idx = mapping[lookup].reshape(h, w)
    idx[rgba[:, :, 3] < 128] = tidx
    return idx


def main() -> None:
    frames = palette_steps(load_frames())

    # indexed-palette: clip 구간 프레임으로만 팔레트/양자화를 만든다(palette_item과 동일).
    frame_count = effective_config(POSE, "resize").get("frame_count", 60)
    clip = select_clip_frames(POSE, frames, frame_count)
    ic = effective_config(POSE, "indexed-palette")
    rgbs = [rgba for _, rgba in clip]
    bin_data, palette, cluster_of_bin = build_palette(rgbs, ic.get("target_colors", 255),
                                                      ic.get("sqrt_weighted", False))
    idx_clip, palette, tidx = quantize_indexed(
        rgbs, bin_data, palette, cluster_of_bin, ic.get("tie_margin", 2.0),
        ic.get("min_neighbor_agree", 2), ic.get("min_alpha_island_ratio", 0.01),
    )
    if "mode_filter_size" in ic:
        idx_clip = apply_mode_filter(idx_clip, ic["mode_filter_size"], ic.get("mode_filter_passes", 1))

    keys, inverse = bin_data[0], bin_data[1]
    mapping = cluster_of_bin[inverse].astype(np.uint8)
    clip_index = dict(zip([name for name, _ in clip], idx_clip))

    # 마스크는 tc 전체 프레임에 필요하므로 모든 프레임에서 한 번씩 계산해 둔다.
    tc_dir = paths.fin_dir(POSE, "tc")
    ic_dir = paths.fin_dir(POSE, "ic")
    for directory in (tc_dir, ic_dir):
        os.makedirs(directory, exist_ok=True)
        reset_frames_dir(directory)

    masks: dict[str, np.ndarray] = {}
    for name, rgba in frames:
        idx = clip_index.get(name)
        if idx is None:
            idx = nearest_index(rgba, keys, mapping, tidx)
        rgb = rgba[:, :, :3]
        m = eat_green_fringe(drop_enclosed_key_green(bg_mask(idx, palette), rgb), rgb)
        m = drop_enclosed_key_green(m, rgb)  # fringe 픽셀 주변에 남은 키그린 포켓 재확인 (원본과 동일한 2차 패스)
        masks[name] = m
        out = rgba.copy()
        out[m, 3] = 0
        out[m, :3] = 0
        Image.fromarray(out, "RGBA").save(os.path.join(tc_dir, name))

    ic_frames = list(zip([name for name, _ in clip], idx_clip))
    ic_count = ic.get("ic_frame_count")  # 선택: 클립 구간 프레임 중 ic만 균등 간격 N장
    if ic_count and len(ic_frames) > ic_count:
        ic_frames = select_even(ic_frames, ic_count)
    for name, idx in ic_frames:
        idx = idx.copy()
        idx[masks[name]] = tidx
        _save_indexed(idx, palette, tidx, os.path.join(ic_dir, name))

    print(f"{POSE}: palette-first done ({len(frames)} tc frames, {len(ic_frames)} ic frames, "
          f"{len(palette)} palette entries)", flush=True)


if __name__ == "__main__":
    main()
