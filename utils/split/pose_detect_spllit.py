# pip install pyyaml
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Dict, Any, Tuple, List

import yaml

# =========================
# CONFIG
# =========================
PROJECT_ROOT = Path("data/azure/train_test_val")          # onde estão train/val/test
SOURCE_DATA_YAML = Path("data.yaml")           # data.yaml "mestre" (33 classes)
POSE_OUT = PROJECT_ROOT / "azure_pose_only"
DETECT_OUT = PROJECT_ROOT / "azure_detect_only"


# =========================
# Helpers
# =========================
def ensure_structure(root: Path):
    for split in ["train", "val", "test"]:
        (root / split / "images").mkdir(parents=True, exist_ok=True)
        (root / split / "labels").mkdir(parents=True, exist_ok=True)


def load_master_data_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"data.yaml não encontrado: {path.resolve()}")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if "names" not in data:
        raise ValueError("data.yaml inválido: faltou 'names'")
    # Ultralytics aceita names como dict {id: name} ou list [name0, ...]
    names = data["names"]
    if isinstance(names, list):
        names = {i: n for i, n in enumerate(names)}
        data["names"] = names
    elif isinstance(names, dict):
        # keys podem vir como str
        data["names"] = {int(k): v for k, v in names.items()}
    else:
        raise ValueError("data.yaml inválido: 'names' deve ser list ou dict")

    return data


def find_class_id(names: Dict[int, str], class_name: str) -> int:
    for k, v in names.items():
        if v == class_name:
            return int(k)
    raise ValueError(f"Classe '{class_name}' não existe em data.yaml")


def save_yaml(data: Dict[str, Any], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def copy_images(split: str, out_root: Path):
    src_img_dir = PROJECT_ROOT / split / "images"
    dst_img_dir = out_root / split / "images"

    for img in src_img_dir.glob("*"):
        if img.is_file():
            shutil.copy2(img, dst_img_dir / img.name)


def process_pose_labels(split: str, flow_arrow_id: int) -> int:
    """
    Mantém apenas:
      - classe flow_arrow_id
      - linhas com 11 colunas (bbox + 2 keypoints)
    Remapeia flow_arrow_id -> 0 (dataset pose só tem 1 classe)
    """
    src_lbl_dir = PROJECT_ROOT / split / "labels"
    dst_lbl_dir = POSE_OUT / split / "labels"

    kept_total = 0

    for lbl_file in src_lbl_dir.glob("*.txt"):
        out_lines: List[str] = []

        with open(lbl_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()

                # pose format: 11 col (cls, x,y,w,h, xk,yk,v, xk,yk,v)
                if len(parts) != 11:
                    continue

                class_id = int(float(parts[0]))
                if class_id != flow_arrow_id:
                    continue

                parts[0] = "0"
                out_lines.append(" ".join(parts))

        with open(dst_lbl_dir / lbl_file.name, "w", encoding="utf-8") as f:
            f.write("\n".join(out_lines))

        kept_total += len(out_lines)

    return kept_total


def process_detect_labels(split: str, flow_arrow_id: int) -> Tuple[int, int]:
    """
    Mantém todas as classes EXCETO flow_arrow
    Converte labels para formato DETECT (5 colunas)
    """
    src_lbl_dir = PROJECT_ROOT / split / "labels"
    dst_lbl_dir = DETECT_OUT / split / "labels"

    kept_total = 0
    dropped = 0

    for lbl_file in src_lbl_dir.glob("*.txt"):
        out_lines: List[str] = []

        with open(lbl_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                parts = line.split()

                # aceitar pose (11) ou detect (5)
                if len(parts) == 11:
                    parts = parts[:5]
                elif len(parts) != 5:
                    dropped += 1
                    continue

                class_id = int(float(parts[0]))
                if class_id == flow_arrow_id:
                    continue

                out_lines.append(" ".join(parts))

        with open(dst_lbl_dir / lbl_file.name, "w", encoding="utf-8") as f:
            f.write("\n".join(out_lines))

        kept_total += len(out_lines)

    return kept_total, dropped


def create_pose_and_detect_data_yamls(
    master: Dict[str, Any],
    flow_arrow_id: int,
) -> Tuple[Path, Path]:
    """
    Cria:
      - train_test_val/aws_pose_only/data.yaml  (1 classe: flow_arrow)
      - train_test_val/aws_detect_only/data.yaml (todas exceto flow_arrow, remapeadas)
    """
    names_master: Dict[int, str] = master["names"]

    # ---- POSE (1 classe) ----
    pose_yaml = {
        "path": ".",                  # dentro da pasta aws_pose_only
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "nc": 1,
        "names": {0: "flow_arrow"},
    }

    # ---- DETECT (remove flow_arrow e remapeia ids) ----
    kept_items = sorted(
        [(i, n) for i, n in names_master.items() if i != flow_arrow_id],
        key=lambda x: x[0],
    )
    # remap old_id -> new_id contínuo
    remap = {old_id: new_id for new_id, (old_id, _) in enumerate(kept_items)}

    detect_names = {remap[old_id]: name for old_id, name in kept_items}

    detect_yaml = {
        "path": ".",
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "nc": len(detect_names),
        "names": detect_names,
    }

    pose_out_path = POSE_OUT / "data.yaml"
    detect_out_path = DETECT_OUT / "data.yaml"
    save_yaml(pose_yaml, pose_out_path)
    save_yaml(detect_yaml, detect_out_path)

    return pose_out_path, detect_out_path


def main():
    print("🔍 Lendo data.yaml mestre:", SOURCE_DATA_YAML.resolve())
    master = load_master_data_yaml(SOURCE_DATA_YAML)

    flow_arrow_id = find_class_id(master["names"], "flow_arrow")
    print(f"✅ flow_arrow id detectado: {flow_arrow_id}")

    # 1) cria estrutura
    ensure_structure(POSE_OUT)
    ensure_structure(DETECT_OUT)

    # 2) cria data.yaml separados
    pose_yaml_path, detect_yaml_path = create_pose_and_detect_data_yamls(master, flow_arrow_id)
    print("🧾 data.yaml criado (pose):  ", pose_yaml_path)
    print("🧾 data.yaml criado (detect):", detect_yaml_path)

    # 3) copia imagens + processa labels
    total_pose = 0
    total_detect = 0
    total_dropped = 0

    for split in ["train", "val", "test"]:
        print(f"\n📂 Processando split: {split}")

        copy_images(split, POSE_OUT)
        copy_images(split, DETECT_OUT)

        pose_kept = process_pose_labels(split, flow_arrow_id)
        detect_kept, dropped = process_detect_labels(split, flow_arrow_id)

        total_pose += pose_kept
        total_detect += detect_kept
        total_dropped += dropped

        print(f"   POSE labels mantidos:   {pose_kept}")
        print(f"   DETECT labels mantidos: {detect_kept}")

    print("\n✅ CONCLUÍDO COM SUCESSO")
    print(f"📊 Total labels POSE (flow_arrow): {total_pose}")
    print(f"📊 Total labels DETECT (outras):   {total_detect}")
    print(f"⚠️ Linhas inválidas descartadas:   {total_dropped}")
    print("\n📁 Novos datasets criados dentro de:")
    print(f"   - {POSE_OUT}/")
    print(f"   - {DETECT_OUT}/")
    print("\n⚠️ IMPORTANTE (DETECT):")
    print("   Os IDs das classes foram REMAPEADOS (contínuos) no data.yaml do detect.")
    print("   Se você tiver algum pós-processamento por ID antigo, ajuste para usar o novo data.yaml.")


if __name__ == "__main__":
    main()