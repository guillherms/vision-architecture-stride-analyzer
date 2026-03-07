from __future__ import annotations

import io
import random
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, List, Tuple

from PIL import Image, ImageEnhance, ImageFilter

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# =========================
# Augment helpers
# =========================
def _jpeg_compress(im: Image.Image, quality: int) -> Image.Image:
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def _resize_degrade(im: Image.Image, scale: float) -> Image.Image:
    w, h = im.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    down = im.resize((nw, nh), resample=Image.BILINEAR)
    up = down.resize((w, h), resample=Image.BILINEAR)
    return up


def _add_gaussian_noise(im: Image.Image, sigma: float) -> Image.Image:
    im = im.convert("RGB")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            nr = int(r + random.gauss(0, sigma))
            ng = int(g + random.gauss(0, sigma))
            nb = int(b + random.gauss(0, sigma))
            px[x, y] = (max(0, min(255, nr)), max(0, min(255, ng)), max(0, min(255, nb)))
    return im


def _to_bw(im: Image.Image) -> Image.Image:
    return im.convert("L").convert("RGB")


# =========================
# Variants
# =========================
AugFn = Callable[[Image.Image], Image.Image]


def build_variants() -> List[Tuple[str, AugFn]]:
    return [
        ("_bw", _to_bw),
        ("_sharp", lambda im: im.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=3))),
        ("_contrast", lambda im: ImageEnhance.Contrast(im).enhance(1.25)),
        ("_gamma_hi", lambda im: ImageEnhance.Brightness(im).enhance(1.12)),
        ("_gamma_lo", lambda im: ImageEnhance.Brightness(im).enhance(0.90)),
        ("_jpeg50", lambda im: _jpeg_compress(im, quality=50)),
        ("_blur1", lambda im: im.filter(ImageFilter.GaussianBlur(radius=0.8))),
        ("_noise6", lambda im: _add_gaussian_noise(im, sigma=6)),
        ("_degrade80", lambda im: _resize_degrade(im, scale=0.80)),
    ]


# =========================
# Stats
# =========================
@dataclass
class AugmentStats:
    created_imgs: int = 0
    created_lbls: int = 0
    missing_labels: int = 0


# =========================
# Main
# =========================
def augment_dataset_to_output(
    images_dir: str | Path,
    labels_dir: str | Path,
    output_dir: str | Path,
    variants_enabled: Iterable[str] | None = None,
) -> AugmentStats:

    images_dir = Path(images_dir)
    labels_dir = Path(labels_dir)
    output_dir = Path(output_dir)

    if not images_dir.exists():
        raise FileNotFoundError(f"images_dir não existe: {images_dir}")
    if not labels_dir.exists():
        raise FileNotFoundError(f"labels_dir não existe: {labels_dir}")

    variants = build_variants()

    if variants_enabled:
        variants_enabled = set(variants_enabled)
        variants = [(suf, fn) for suf, fn in variants if suf in variants_enabled]

    stats = AugmentStats()

    for img_path in images_dir.rglob("*"):
        if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTS:
            continue

        rel = img_path.relative_to(images_dir)
        label_path = (labels_dir / rel).with_suffix(".txt")

        # 1️⃣ Copiar imagem original para output
        original_out_img = output_dir / "images" / rel
        original_out_lbl = output_dir / "labels" / rel.with_suffix(".txt")

        original_out_img.parent.mkdir(parents=True, exist_ok=True)
        original_out_lbl.parent.mkdir(parents=True, exist_ok=True)

        shutil.copy2(img_path, original_out_img)

        if label_path.exists():
            shutil.copy2(label_path, original_out_lbl)
        else:
            stats.missing_labels += 1

        # 2️⃣ Criar variações
        with Image.open(img_path) as im0:
            im0 = im0.convert("RGB")

            for suf, fn in variants:
                aug_img = fn(im0)

                out_img = original_out_img.with_name(f"{original_out_img.stem}{suf}{original_out_img.suffix}")
                out_lbl = original_out_lbl.with_name(f"{original_out_lbl.stem}{suf}.txt")

                aug_img.save(out_img)
                stats.created_imgs += 1

                if label_path.exists():
                    shutil.copy2(label_path, out_lbl)
                    stats.created_lbls += 1
                else:
                    stats.missing_labels += 1

    print("✅ Dataset gerado em:", output_dir.resolve())
    print(f"Imagens augment criadas: {stats.created_imgs}")
    print(f"Labels copiados:        {stats.created_lbls}")
    print(f"Labels faltando:        {stats.missing_labels}")

    return stats


if __name__ == "__main__":
    # augment_dataset_to_output(
    #     images_dir="data/aws/images",
    #     labels_dir="data/aws/labels",
    #     output_dir="data/aws/augmented",
    # )
    
    augment_dataset_to_output(
        images_dir="data/azure/images",
        labels_dir="data/azure/labels",
        output_dir="data/azure/augmented",
    )