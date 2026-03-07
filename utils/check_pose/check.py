from __future__ import annotations
from pathlib import Path

# =========================
# CONFIG
# =========================
ROOT = Path("data/aws/aws_pose_only")   # pasta que contém train/ val/ test
SPLITS = ["train", "val", "test"]

DELETE_EMPTY = False        # True = deleta labels vazios
DELETE_IMAGE_TOO = False    # True = também deleta a imagem correspondente (cuidado)

IMAGE_EXTS = [".jpg", ".jpeg", ".png", ".webp"]


# =========================
# HELPERS
# =========================
def is_empty_label_file(p: Path) -> bool:
    """Considera vazio se não tiver texto útil (só whitespace/linhas vazias)."""
    try:
        txt = p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        # se não conseguir ler, trate como "problemático" (não apaga automaticamente)
        return False
    return txt.strip() == ""


def find_image_for_label(images_dir: Path, stem: str) -> Path | None:
    for ext in IMAGE_EXTS:
        cand = images_dir / f"{stem}{ext}"
        if cand.exists():
            return cand
    return None


def scan_and_optionally_delete(root: Path, splits: list[str], delete_empty: bool, delete_image_too: bool) -> None:
    total_labels = 0
    total_empty = 0
    deleted_labels = 0
    deleted_images = 0

    for split in splits:
        labels_dir = root / split / "labels"
        images_dir = root / split / "images"

        if not labels_dir.exists():
            print(f"⚠️ {split}: pasta de labels não encontrada: {labels_dir}")
            continue

        empty_files: list[Path] = []
        label_files = sorted(labels_dir.glob("*.txt"))
        total_labels += len(label_files)

        for lbl in label_files:
            if is_empty_label_file(lbl):
                empty_files.append(lbl)

        total_empty += len(empty_files)

        print(f"\n=== {split.upper()} ===")
        print(f"Labels encontrados: {len(label_files)}")
        print(f"Labels vazios:      {len(empty_files)}")

        # imprime até 30 pra não poluir (ajuste se quiser)
        for lbl in empty_files[:30]:
            print(f"  - {lbl.name}")

        if len(empty_files) > 30:
            print(f"  ... +{len(empty_files) - 30} arquivos vazios")

        # deletar se ativado
        if delete_empty and empty_files:
            for lbl in empty_files:
                stem = lbl.stem
                lbl.unlink(missing_ok=True)
                deleted_labels += 1

                if delete_image_too:
                    img = find_image_for_label(images_dir, stem)
                    if img:
                        img.unlink(missing_ok=True)
                        deleted_images += 1

            print(f"🗑️ Deletados: {len(empty_files)} labels vazios"
                  + (f" + {deleted_images} imagens" if delete_image_too else ""))

    print("\n===== RESUMO =====")
    print(f"Total labels:   {total_labels}")
    print(f"Total vazios:   {total_empty}")
    if delete_empty:
        print(f"Deletados lbl:  {deleted_labels}")
        if delete_image_too:
            print(f"Deletados img:  {deleted_images}")


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    scan_and_optionally_delete(
        root=ROOT,
        splits=SPLITS,
        delete_empty=DELETE_EMPTY,
        delete_image_too=DELETE_IMAGE_TOO,
    )