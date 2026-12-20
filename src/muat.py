from pathlib import Path
import hashlib
import re
import numpy as np

# Pemetaan bulan dari Tabel 4.3 panduan (hlm. 10)
BATCH_MONTHS = {
    1: [1, 2],
    2: [3, 4, 8, 9, 10],
    3: [11, 12, 13],
    4: [14, 15],
    5: [16],
    6: [17, 18, 19, 20],
    7: [21],
    8: [22, 23],
    9: [24, 30],
    10: [36],
}
NAMA_GAS = ["etanol", "etilena", "amonia", "asetaldehida", "aseton", "toluena"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def muat_d2(folder: Path):
    # Urutkan secara numerik (batch1..batch10), bukan leksikografis (1, 10, 2)
    files = sorted(
        folder.rglob("batch*.dat"),
        key=lambda p: int(re.search(r"batch(\d+)\.dat$", p.name).group(1)),
    )
    if len(files) != 10:
        raise FileNotFoundError(f"Ditemukan {len(files)} berkas batch*.dat (harus 10).")

    X_list, y_list, conc_list, batch_list = [], [], [], []
    audit = []

    for fp in files:
        batch_id = int(re.search(r"batch(\d+)\.dat$", fp.name).group(1))
        total_lines = parsed = skipped = non_finite = missing_feat = 0

        with fp.open("r", encoding="utf-8", errors="strict") as f:
            for line_no, raw in enumerate(f, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                total_lines += 1
                parts = line.split()
                if ";" not in parts[0]:
                    skipped += 1
                    continue
                cls_s, conc_s = parts[0].split(";", maxsplit=1)
                cls_id = int(cls_s)  # 1..6
                conc = float(conc_s)

                vec = np.zeros(128, dtype=np.float64)
                seen = 0
                for tok in parts[1:]:
                    idx_s, val_s = tok.split(":", maxsplit=1)
                    idx = int(idx_s)
                    if not (1 <= idx <= 128):
                        raise ValueError(f"{fp.name}:{line_no} indeks di luar 1..128: {idx}")
                    vec[idx - 1] = float(val_s)
                    seen += 1

                if seen != 128:
                    missing_feat += 1
                if not np.isfinite(vec).all() or not np.isfinite(conc):
                    non_finite += 1
                    skipped += 1
                    continue

                X_list.append(vec)
                y_list.append(cls_id - 1)  # 0..5 sesuai Listing A.1 (label_idx)
                conc_list.append(conc)
                batch_list.append(batch_id)
                parsed += 1

        audit.append({
            "file": fp.name,
            "batch": batch_id,
            "sha256": sha256_file(fp),
            "total_lines": total_lines,
            "parsed": parsed,
            "skipped": skipped,
            "non_finite": non_finite,
            "sparse_rows_lt_128": missing_feat,
        })

    return (
        np.vstack(X_list),
        np.array(y_list, dtype=np.int64),
        np.array(conc_list, dtype=np.float64),
        np.array(batch_list, dtype=np.int64),
        audit,
    )


if __name__ == "__main__":
    X, y, conc, batch, audit = muat_d2(Path("data/raw/d2"))
    print(f"Total terbaca: {len(y)} baris x {X.shape[1]} fitur")
    for row in audit:
        b = row["batch"]
        mask = batch == b
        vals, cnts = np.unique(y[mask] + 1, return_counts=True)
        dist = dict(zip(vals.tolist(), cnts.tolist()))
        print(f"B{b:02d} ({row['file']}): parsed={row['parsed']}, skip={row['skipped']}, "
              f"sparse={row['sparse_rows_lt_128']}, kelas={dist}")