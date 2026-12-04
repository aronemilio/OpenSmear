from pathlib import Path

from src.eval.metrics import classification_metrics
from src.models.train import build_split_manifests, load_config


def test_classification_metrics_perfect_and_imperfect():
    res = classification_metrics([0, 0, 1, 1], [0, 1, 1, 1], num_classes=2)
    assert res["accuracy"] == 0.75
    assert res["confusion_matrix"] == [[1, 1], [0, 2]]
    assert 0.0 < res["macro_f1"] < 1.0


def test_load_config_and_build_split_manifests(tmp_path: Path):
    cfg = load_config("configs/default.yaml")
    assert cfg["model"]["name"] == "resnet18"

    raw_csv = tmp_path / "manifest.csv"
    lines = ["image_path,slide_id,label"]
    for i in range(18):
        lines.append(f"img_{i}.png,slide_{i // 3},{i % 2}")
    raw_csv.write_text("\n".join(lines) + "\n", encoding="utf-8")

    counts = build_split_manifests(raw_csv, tmp_path / "splits", seed=42)
    assert sum(counts.values()) == 18
    assert all((tmp_path / "splits" / f"{s}.csv").exists() for s in ("train", "val", "test"))
