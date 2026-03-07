from __future__ import annotations

import random
import shutil
from pathlib import Path
from typing import Iterable

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def split_yolo_train_val_test(
    images_dir: str | Path,
    labels_dir: str | Path,
    out_root: str | Path = ".",
    train_ratio: float = 0.7,
    val_ratio: float = 0.2,
    test_ratio: float = 0.1,
    seed: int = 42,
    move_files: bool = False,
    variant_suffixes: Iterable[str] = (
        "_bw",
        "_sharp",
        "_contrast",
        "_gamma_hi",
        "_gamma_lo",
        "_jpeg50",
        "_blur1",
        "_noise6",
        "_degrade80",
    ),
) -> None:
    """
    Gera split no formato:
      out_root/
        train/images, train/labels
        val/images,   val/labels
        test/images,  test/labels

    Mantém variantes (ex: _bw, _sharp...) no mesmo split.
    """

    total = train_ratio + val_ratio + test_ratio
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"Ratios devem somar 1.0. Atual: {total}")

    images_dir = Path(images_dir)
    labels_dir = Path(labels_dir)
    out_root = Path(out_root)

    if not images_dir.exists():
        raise FileNotFoundError(f"images_dir não existe: {images_dir}")
    if not labels_dir.exists():
        raise FileNotFoundError(f"labels_dir não existe: {labels_dir}")

    # ✅ formato igual ao seu print
    out = {
        "train": (out_root / "train" / "images", out_root / "train" / "labels"),
        "val":   (out_root / "val" / "images",   out_root / "val" / "labels"),
        "test":  (out_root / "test" / "images",  out_root / "test" / "labels"),
    }
    for _, (img_dir, lbl_dir) in out.items():
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)

    imgs = [
        p for p in images_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
    ]

    variant_suffixes = tuple(sorted(set(variant_suffixes), key=len, reverse=True))

    def base_stem(stem: str) -> str:
        # remove sufixos conhecidos repetidamente
        changed = True
        while changed:
            changed = False
            for suf in variant_suffixes:
                if stem.endswith(suf):
                    stem = stem[: -len(suf)]
                    changed = True
                    break
        return stem

    # Agrupa por base + pasta relativa (pra não misturar coisas com mesmo nome em pastas diferentes)
    groups: dict[str, list[Path]] = {}
    for img in imgs:
        rel = img.relative_to(images_dir)
        rel_parent = rel.parent.as_posix()
        b = base_stem(img.stem)
        key = f"{rel_parent}/{b}" if rel_parent != "." else b
        groups.setdefault(key, []).append(img)

    bases = list(groups.keys())
    random.seed(seed)
    random.shuffle(bases)

    n = len(bases)
    n_train = int(n * train_ratio)
    n_val = int(n * val_ratio)
    train_bases = set(bases[:n_train])
    val_bases = set(bases[n_train:n_train + n_val])

    def split_of(base_key: str) -> str:
        if base_key in train_bases:
            return "train"
        if base_key in val_bases:
            return "val"
        return "test"

    def put(src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if move_files:
            shutil.move(str(src), str(dst))
        else:
            shutil.copy2(src, dst)

    missing_labels = 0
    total_imgs = 0

    for base_key, img_list in groups.items():
        split = split_of(base_key)
        img_dst_dir, lbl_dst_dir = out[split]

        for img_path in img_list:
            put(img_path, img_dst_dir / img_path.name)
            total_imgs += 1

            # tenta label espelhando a estrutura
            rel = img_path.relative_to(images_dir)
            lbl_src1 = (labels_dir / rel).with_suffix(".txt")
            # fallback: labels "flat"
            lbl_src2 = labels_dir / f"{img_path.stem}.txt"

            if lbl_src1.exists():
                put(lbl_src1, lbl_dst_dir / lbl_src1.name)
            elif lbl_src2.exists():
                put(lbl_src2, lbl_dst_dir / lbl_src2.name)
            else:
                missing_labels += 1
                print(f"⚠️ Label não encontrado para {img_path.name}")

    print("✅ Split concluído!")
    print(f"📦 Grupos (base): {n}")
    print(f"🟢 Train: {len(train_bases)} | 🔵 Val: {len(val_bases)} | 🟣 Test: {n - len(train_bases) - len(val_bases)}")
    print(f"🖼️ Imagens processadas: {total_imgs}")
    print(f"⚠️ Imagens sem label correspondente: {missing_labels}")
    print(f"📁 Modo: {'MOVE' if move_files else 'COPY'}")
    print(f"📂 Saída: {out_root/'train'}, {out_root/'val'}, {out_root/'test'}")


if __name__ == "__main__":
    split_yolo_train_val_test(
        images_dir="./data/azure/augmented/images",
        labels_dir="./data/azure/augmented/labels",
        out_root="./data/azure/train_test_val",
        train_ratio=0.7,
        val_ratio=0.2,
        test_ratio=0.1,
        seed=42,
        move_files=False,
    )