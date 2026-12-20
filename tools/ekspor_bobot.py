from pathlib import Path
import csv
import hashlib
import sys
import joblib
import numpy as np
from sklearn.metrics import balanced_accuracy_score, f1_score

sys.path.append("src")
from muat import muat_d1

SEED = 20262027
MODEL_PATH = Path("hasil/model_P1_logreg.pkl")
OUT_MODEL_RS = Path("firmware/src/model.rs")
OUT_VEC_CSV = Path("hasil/vektor_acuan.csv")
OUT_VEC_RS = Path("firmware/src/vektor_acuan.rs")
OUT_MODEL_RS.parent.mkdir(parents=True, exist_ok=True)


def softmax(z: np.ndarray) -> np.ndarray:
    z_shift = z - np.max(z, axis=1, keepdims=True)
    e = np.exp(z_shift)
    return e / np.sum(e, axis=1, keepdims=True)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fmt_f32_arr(arr):
    return ", ".join(f"{float(v):.8e}_f32" for v in arr)


bundle = joblib.load(MODEL_PATH)
pipe = bundle["pipeline"]
label_names = bundle["label_names"]
scaler = pipe.named_steps["scaler"]
clf = pipe.named_steps["clf"]

n_kelas = len(label_names)
mean = scaler.mean_.astype(np.float32)
scale_in = scaler.scale_.astype(np.float32)
W = clf.coef_.astype(np.float32)       # (12, 432)
b = clf.intercept_.astype(np.float32)  # (12,)
n_fitur = W.shape[1]

# Kuantisasi simetris int8 satu skala untuk bobot
max_abs = float(np.max(np.abs(W)))
bobot_skala = np.float32(max_abs / 127.0 if max_abs > 0 else 1.0)
W_q = np.clip(np.round(W / bobot_skala), -127, 127).astype(np.int8)

# Muat seluruh 58 sampel D1 untuk cek dampak kuantisasi & vektor acuan
df, X, y_lab, y_gas, batch, day, feat_cols, _ = muat_d1(Path("data/raw/d1/features.csv"))
label_to_idx = {name: i for i, name in enumerate(label_names)}
y_true = np.array([label_to_idx[name] for name in y_lab], dtype=np.int64)
X_f32 = X.astype(np.float32)

X_sc = (X_f32 - mean) / scale_in
logits_f32 = X_sc @ W.T + b
probs_f32 = softmax(logits_f32)
pred_f32 = np.argmax(logits_f32, axis=1)

logits_q = (X_sc @ W_q.astype(np.float32).T) * bobot_skala + b
probs_q = softmax(logits_q)
pred_q = np.argmax(logits_q, axis=1)

print(f"Python f32 -> Macro-F1: {f1_score(y_true, pred_f32, average='macro'):.6f}, "
      f"BalAcc: {balanced_accuracy_score(y_true, pred_f32):.6f}")
print(f"Sim int8   -> Macro-F1: {f1_score(y_true, pred_q, average='macro'):.6f}, "
      f"BalAcc: {balanced_accuracy_score(y_true, pred_q):.6f}")
print(f"Selisih prob maks (f32 vs sim int8): {np.max(np.abs(probs_f32 - probs_q)):.6e}, "
      f"Beda label: {int(np.sum(pred_f32 != pred_q))}/{len(y_true)}")

byte_bobot_q = W_q.nbytes
byte_total = mean.nbytes + scale_in.nbytes + W_q.nbytes + bobot_skala.nbytes + b.nbytes
print(f"Ukuran bobot_q: {byte_bobot_q} byte | Total konstanta model: {byte_total} byte")

# Tulis firmware/src/model.rs
labels_rs = ", ".join(f'"{name}"' for name in label_names)
rows_q = [", ".join(str(int(v)) for v in row) for row in W_q]
w_q_body = ",\n    ".join(f"[{r}]" for r in rows_q)

rs_code = f"""// DIBANGKITKAN OLEH tools/ekspor_bobot.py — JANGAN DIEDIT MANUAL.
// sumber_model: {MODEL_PATH.as_posix()}
// sha256_model: {sha256_file(MODEL_PATH)}
// seed: {SEED}
// skema: int8 simetris satu skala per lapis (bobot i8, input/aktivasi f32)

pub const JUMLAH_FITUR: usize = {n_fitur};
pub const JUMLAH_KELAS: usize = {n_kelas};
pub const NAMA_KELAS: [&str; JUMLAH_KELAS] = [{labels_rs}];

pub const FITUR_RERATA: [f32; JUMLAH_FITUR] = [
    {fmt_f32_arr(mean)}
];

pub const FITUR_SKALA: [f32; JUMLAH_FITUR] = [
    {fmt_f32_arr(scale_in)}
];

pub const BOBOT_Q: [[i8; JUMLAH_FITUR]; JUMLAH_KELAS] = [
    {w_q_body}
];

pub const BOBOT_SKALA: f32 = {float(bobot_skala):.8e}_f32;

pub const BIAS: [f32; JUMLAH_KELAS] = [
    {fmt_f32_arr(b)}
];
"""
OUT_MODEL_RS.write_text(rs_code, encoding="utf-8")
print(f"model.rs ditulis | SHA-256={sha256_file(OUT_MODEL_RS)}")

# Simpan seluruh 58 sampel D1 sebagai vektor acuan
with OUT_VEC_CSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    header = (
        ["idx", "day", "y_true", "label_f32", "label_q"]
        + [f"pf32_{k}" for k in range(n_kelas)]
        + [f"pq_{k}" for k in range(n_kelas)]
        + [f"x_{i}" for i in range(n_fitur)]
    )
    w.writerow(header)
    for i in range(len(X_f32)):
        w.writerow(
            [i, str(day[i]), int(y_true[i]), int(pred_f32[i]), int(pred_q[i])]
            + [f"{probs_f32[i, k]:.8e}" for k in range(n_kelas)]
            + [f"{probs_q[i, k]:.8e}" for k in range(n_kelas)]
            + [f"{X_f32[i, j]:.8e}" for j in range(n_fitur)]
        )

vec_entries = [
    f"    VektorAcuan {{ idx: {i}, label_f32: {int(pred_f32[i])}, "
    f"skor_f32: [{fmt_f32_arr(probs_f32[i])}], x: [{fmt_f32_arr(X_f32[i])}] }}"
    for i in range(len(X_f32))
]
vec_body = ",\n".join(vec_entries)
vec_rs = f"""// DIBANGKITKAN OLEH tools/ekspor_bobot.py — JANGAN DIEDIT MANUAL.
pub struct VektorAcuan {{
    pub idx: usize,
    pub label_f32: usize,
    pub skor_f32: [f32; {n_kelas}],
    pub x: [f32; {n_fitur}],
}}

pub const VEKTOR_UJI: [VektorAcuan; {len(X_f32)}] = [
{vec_body}
];
"""
OUT_VEC_RS.write_text(vec_rs, encoding="utf-8")
print(f"Tulis {len(X_f32)} vektor acuan ke {OUT_VEC_CSV} dan {OUT_VEC_RS}")