from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple
import yaml


# =========================
# CONFIG
# =========================
SPLITS = ["train", "val", "test"]
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# =========================
# STATS
# =========================
@dataclass
class MergeStats:
    copied_images: int = 0
    copied_labels: int = 0
    skipped_images: int = 0
    skipped_labels: int = 0
    missing_labels_for_images: int = 0
    missing_images_for_labels: int = 0


# =========================
# HELPERS
# =========================
def _safe_copy(src: Path, dst: Path, overwrite: bool) -> bool:
    """Copy file if needed. Returns True if copied, False if skipped."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and not overwrite:
        return False
    shutil.copy2(src, dst)
    return True


def _list_images(img_dir: Path) -> List[Path]:
    if not img_dir.exists():
        return []
    return [p for p in img_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS]


def _list_labels(lbl_dir: Path) -> List[Path]:
    if not lbl_dir.exists():
        return []
    return [p for p in lbl_dir.iterdir() if p.is_file() and p.suffix.lower() == ".txt"]


def _unique_name(dst_dir: Path, filename: str, prefix: str) -> str:
    """
    If filename already exists in dst_dir, prepend prefix.
    If still exists, add incremental counter.
    """
    base = Path(filename).stem
    ext = Path(filename).suffix
    candidate = f"{base}{ext}"
    if not (dst_dir / candidate).exists():
        return candidate

    candidate = f"{prefix}__{base}{ext}"
    if not (dst_dir / candidate).exists():
        return candidate

    i = 2
    while True:
        candidate = f"{prefix}__{base}__{i}{ext}"
        if not (dst_dir / candidate).exists():
            return candidate
        i += 1


def _load_yaml(yaml_path: Path) -> Dict:
    if not yaml_path.exists():
        return {}
    return yaml.safe_load(yaml_path.read_text(encoding="utf-8")) or {}


def _normalize_names(data: Dict) -> Dict[int, str]:
    """
    Return names as dict[int,str] if present.
    Ultralytics allows list or dict.
    """
    names = data.get("names")
    if names is None:
        return {}
    if isinstance(names, list):
        return {i: n for i, n in enumerate(names)}
    if isinstance(names, dict):
        out = {}
        for k, v in names.items():
            out[int(k)] = v
        return out
    return {}


def _write_yaml(data: Dict, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def _assert_same_mapping(a_yaml: Path, b_yaml: Path, what: str) -> None:
    """
    Ensure both datasets use the same class mapping.
    If mismatch, raise with helpful message.
    """
    a = _normalize_names(_load_yaml(a_yaml))
    b = _normalize_names(_load_yaml(b_yaml))

    if not a or not b:
        # if one missing, we won't block merge; but it's better to have both
        return

    if a != b:
        # show minimal diff
        a_items = set(a.items())
        b_items = set(b.items())
        only_a = sorted(list(a_items - b_items))[:10]
        only_b = sorted(list(b_items - a_items))[:10]
        raise ValueError(
            f"❌ Mapeamento de classes diferente em {what}.\n"
            f"- {a_yaml}\n- {b_yaml}\n"
            f"Apenas no primeiro (até 10): {only_a}\n"
            f"Apenas no segundo (até 10): {only_b}\n"
            f"➡️ Sugestão: alinhe os data.yaml antes de mesclar."
        )


# =========================
# MERGE CORE
# =========================
def merge_two_sources_into_one(
    src_root: Path,
    dst_root: Path,
    source_prefix: str,
    overwrite: bool = False,
) -> MergeStats:
    """
    Merge src_root/{train,val,test}/{images,labels} into dst_root/{train,val,test}/{images,labels}.
    Renames on collision using source_prefix.
    """
    stats = MergeStats()

    for split in SPLITS:
        src_img_dir = src_root / split / "images"
        src_lbl_dir = src_root / split / "labels"

        dst_img_dir = dst_root / split / "images"
        dst_lbl_dir = dst_root / split / "labels"
        dst_img_dir.mkdir(parents=True, exist_ok=True)
        dst_lbl_dir.mkdir(parents=True, exist_ok=True)

        # Copy images + matching labels
        images = _list_images(src_img_dir)
        labels_by_stem = {p.stem: p for p in _list_labels(src_lbl_dir)}

        for img in images:
            # decide destination filename (avoid collisions)
            dst_img_name = _unique_name(dst_img_dir, img.name, prefix=source_prefix)
            dst_img_path = dst_img_dir / dst_img_name

            copied = _safe_copy(img, dst_img_path, overwrite=overwrite)
            if copied:
                stats.copied_images += 1
            else:
                stats.skipped_images += 1

            # copy label with same stem
            lbl = labels_by_stem.get(img.stem)
            if lbl:
                dst_lbl_name = Path(dst_img_name).with_suffix(".txt").name
                dst_lbl_path = dst_lbl_dir / dst_lbl_name
                copied_lbl = _safe_copy(lbl, dst_lbl_path, overwrite=overwrite)
                if copied_lbl:
                    stats.copied_labels += 1
                else:
                    stats.skipped_labels += 1
            else:
                stats.missing_labels_for_images += 1

        # Check labels that don't have images
        img_stems = {p.stem for p in images}
        for lbl in _list_labels(src_lbl_dir):
            if lbl.stem not in img_stems:
                stats.missing_images_for_labels += 1

    return stats


def merge_aws_azure_datasets(
    base_dir: str | Path = "data",
    out_pose_dir: str | Path = "data/pose_only",
    out_detect_dir: str | Path = "data/detect_only",
    overwrite: bool = False,
) -> None:
    """
    Expected structure:
      data/aws/aws_pose_only
      data/aws/aws_detect_only
      data/azure/azure_pose_only
      data/azure/azure_detect_only
    Each has train/val/test with images/labels and a data.yaml.
    """

    base_dir = Path(base_dir)
    out_pose_dir = Path(out_pose_dir)
    out_detect_dir = Path(out_detect_dir)

    aws_pose = base_dir / "aws" / "aws_pose_only"
    aws_detect = base_dir / "aws" / "aws_detect_only"
    azure_pose = base_dir / "azure" / "azure_pose_only"
    azure_detect = base_dir / "azure" / "azure_detect_only"

    for p in [aws_pose, aws_detect, azure_pose, azure_detect]:
        if not p.exists():
            raise FileNotFoundError(f"Fonte não encontrada: {p}")

    # (1) validate mapping consistency (recommended)
    _assert_same_mapping(aws_pose / "data.yaml", azure_pose / "data.yaml", what="POSE")
    _assert_same_mapping(aws_detect / "data.yaml", azure_detect / "data.yaml", what="DETECT")

    # (2) merge pose
    print("🔁 Mesclando POSE...")
    pose_stats_aws = merge_two_sources_into_one(aws_pose, out_pose_dir, source_prefix="aws", overwrite=overwrite)
    pose_stats_az = merge_two_sources_into_one(azure_pose, out_pose_dir, source_prefix="azure", overwrite=overwrite)

    # Copy data.yaml (prefer AWS as canonical)
    if (aws_pose / "data.yaml").exists():
        _safe_copy(aws_pose / "data.yaml", out_pose_dir / "data.yaml", overwrite=True)

    # (3) merge detect
    print("🔁 Mesclando DETECT...")
    det_stats_aws = merge_two_sources_into_one(aws_detect, out_detect_dir, source_prefix="aws", overwrite=overwrite)
    det_stats_az = merge_two_sources_into_one(azure_detect, out_detect_dir, source_prefix="azure", overwrite=overwrite)

    if (aws_detect / "data.yaml").exists():
        _safe_copy(aws_detect / "data.yaml", out_detect_dir / "data.yaml", overwrite=True)

    # Summary
    def show(title: str, s1: MergeStats, s2: MergeStats):
        total_imgs = s1.copied_images + s2.copied_images
        total_lbls = s1.copied_labels + s2.copied_labels
        print(f"\n✅ {title} - RESUMO")
        print(f"Imagens copiadas: {total_imgs}")
        print(f"Labels copiados:  {total_lbls}")
        print(f"Labels faltando p/ imagens: {s1.missing_labels_for_images + s2.missing_labels_for_images}")
        print(f"Labels sem imagem na fonte: {s1.missing_images_for_labels + s2.missing_images_for_labels}")

    show("POSE", pose_stats_aws, pose_stats_az)
    show("DETECT", det_stats_aws, det_stats_az)

    print("\n📁 Saída:")
    print(f" - {out_pose_dir.resolve()}")
    print(f" - {out_detect_dir.resolve()}")


if __name__ == "__main__":
    merge_aws_azure_datasets(
        base_dir="data",
        out_pose_dir="data/pose_only",
        out_detect_dir="data/detect_only",
        overwrite=False,
    )