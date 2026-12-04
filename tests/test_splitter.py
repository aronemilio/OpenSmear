from src.data.splitter import grouped_train_val_test_split


def test_grouped_split_has_no_leakage():
    groups = [f"slide_{i // 3}" for i in range(30)]  # 10 láminas, 3 imágenes c/u
    train_idx, val_idx, test_idx = grouped_train_val_test_split(groups, seed=42)

    assert len(train_idx) + len(val_idx) + len(test_idx) == len(groups)
    train_g = {groups[i] for i in train_idx}
    val_g = {groups[i] for i in val_idx}
    test_g = {groups[i] for i in test_idx}

    assert train_g.isdisjoint(val_g)
    assert train_g.isdisjoint(test_g)
    assert val_g.isdisjoint(test_g)
