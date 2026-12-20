from pathlib import Path
import hashlib
import re
import numpy as np
import pandas as pd

META_COLS = ["exp", "batch", "ace_conc", "eth_conc", "gas", "lab", "col"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ekstrak_hari(batch_str: str) -> str:
    m = re.match(r"^(day-\d+)", str(batch_str).strip())
    return m.group(1) if m else str(batch_str).strip()


def muat_d1(csv_path: Path = Path("data/raw/d1/features.csv")):
    if not csv_path.exists():
        raise FileNotFoundError(f"Berkas tidak ditemukan: {csv_path}")

    df = pd.read_csv(csv_path)
    feat_cols = [c for c in df.columns if c not in META_COLS]

    X = df[feat_cols].to_numpy(dtype=np.float64)
    y_lab = df["lab"].to_numpy()
    y_gas = df["gas"].astype(str).to_numpy()
    batch = df["batch"].astype(str).to_numpy()
    day = np.array([ekstrak_hari(b) for b in batch])

    nan_count = int(np.isnan(X).sum())
    inf_count = int(np.isinf(X).sum())
    meta_nan = int(df[META_COLS].isna().sum().sum())

    audit = {
        "file": csv_path.as_posix(),
        "sha256": sha256_file(csv_path),
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "n_features": int(len(feat_cols)),
        "meta_cols": META_COLS,
        "nan_features": nan_count,
        "inf_features": inf_count,
        "nan_meta": meta_nan,
    }
    return df, X, y_lab, y_gas, batch, day, feat_cols, audit


if __name__ == "__main__":
    df, X, y_lab, y_gas, batch, day, feat_cols, audit = muat_d1()
    print(f"Berkas       : {audit['file']}")
    print(f"SHA-256      : {audit['sha256']}")
    print(f"Dimensi      : {audit['n_rows']} baris x {audit['n_cols']} kolom ({audit['n_features']} fitur)")
    print(f"NaN / Inf    : fitur_nan={audit['nan_features']}, fitur_inf={audit['inf_features']}, meta_nan={audit['nan_meta']}")
    print("\nDistribusi kolom 'batch' (dan hari):")
    print(pd.crosstab(batch, day))
    print("\nDistribusi kolom 'gas':")
    print(df["gas"].value_counts().sort_index().to_dict())
    print("\nDistribusi kolom 'lab' (12 kelas) vs 'gas':")
    print(df.groupby(["lab", "gas", "ace_conc", "eth_conc"]).size().reset_index(name="jumlah").to_string(index=False))
    print("\nDistribusi 'lab' per hari:")
    print(pd.crosstab(df["lab"], day))