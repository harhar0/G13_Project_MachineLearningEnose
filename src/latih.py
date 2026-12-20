from pathlib import Path
import csv
import json
import platform
import joblib
import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from muat import muat_d1

SEED = 20262027
HASIL = Path("hasil")
HASIL.mkdir(exist_ok=True)

# 1. Catat versi lingkungan untuk reproduktibilitas
(HASIL / "lingkungan.txt").write_text(
    f"python={platform.python_version()}\n"
    f"numpy={np.__version__}\n"
    f"scikit-learn={sklearn.__version__}\n"
    f"joblib={joblib.__version__}\n"
    f"seed={SEED}\n",
    encoding="utf-8",
)

# 2. Muat data D1
df, X, y_lab, y_gas, batch, day, feat_cols, audit = muat_d1(Path("data/raw/d1/features.csv"))
label_names = sorted(np.unique(y_lab).tolist())
label_to_idx = {name: i for i, name in enumerate(label_names)}
y = np.array([label_to_idx[name] for name in y_lab], dtype=np.int64)
days = sorted(np.unique(day).tolist())

print(f"Dataset D1: {X.shape[0]} sampel, {X.shape[1]} fitur, {len(label_names)} kelas")
print(f"Hari (grup CV): {days}")

# 3. Leave-One-Day-Out CV (4 lipatan) + seleksi hyperparameter alpha (= 1/C)
kandidat_C = [0.01, 0.1, 1.0, 10.0]
skor_cv = {}
hasil_per_C = {}

for c_val in kandidat_C:
    f1s, bals, accs = [], [], []
    for test_day in days:
        tr = day != test_day
        va = day == test_day
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(alpha=1.0 / c_val, max_iter=2000, random_state=SEED)),
        ])
        pipe.fit(X[tr], y[tr])
        pred = pipe.predict(X[va])
        present = sorted(np.unique(y[va]).tolist())

        f1s.append(f1_score(y[va], pred, labels=present, average="macro", zero_division=0))
        bals.append(balanced_accuracy_score(y[va], pred))
        accs.append(accuracy_score(y[va], pred))

    skor_cv[c_val] = float(np.mean(f1s))
    hasil_per_C[c_val] = {
        "macro_f1_mean": float(np.mean(f1s)),
        "macro_f1_std": float(np.std(f1s)),
        "bal_acc_mean": float(np.mean(bals)),
        "bal_acc_std": float(np.std(bals)),
        "acc_mean": float(np.mean(accs)),
        "acc_std": float(np.std(accs)),
    }

best_C = max(skor_cv, key=skor_cv.get)
print("\nSkor Leave-One-Day-Out CV (Macro-F1 rata-rata):")
for c_val, stats in hasil_per_C.items():
    print(
        f"  C={c_val:<4} (alpha={1.0/c_val:<5.2f}) -> "
        f"Macro-F1={stats['macro_f1_mean']:.4f} ± {stats['macro_f1_std']:.4f}, "
        f"BalAcc={stats['bal_acc_mean']:.4f} ± {stats['bal_acc_std']:.4f}, "
        f"Acc={stats['acc_mean']:.4f} ± {stats['acc_std']:.4f}"
    )
print(f"best_C = {best_C} (alpha = {1.0 / best_C})")

# 4. Evaluasi detail per lipatan untuk best_C & akumulasi matriks kerancuan
rows_lipatan = []
cm_total = np.zeros((len(label_names), len(label_names)), dtype=np.int64)
oof_pred = np.zeros_like(y)
detail_lipatan = {}

print("\nHasil detail per hari (uji) untuk best_C:")
for fold_idx, test_day in enumerate(days, start=1):
    tr = day != test_day
    va = day == test_day
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(alpha=1.0 / best_C, max_iter=2000, random_state=SEED)),
    ])
    pipe.fit(X[tr], y[tr])
    pred = pipe.predict(X[va])
    oof_pred[va] = pred

    present = sorted(np.unique(y[va]).tolist())
    absent = [label_names[k] for k in range(len(label_names)) if k not in present]

    macro_f1 = f1_score(y[va], pred, labels=present, average="macro", zero_division=0)
    bal_acc = balanced_accuracy_score(y[va], pred)
    acc = accuracy_score(y[va], pred)
    cm = confusion_matrix(y[va], pred, labels=list(range(len(label_names))))
    cm_total += cm

    rows_lipatan.append([
        fold_idx,
        test_day,
        int(np.sum(tr)),
        int(np.sum(va)),
        len(present),
        len(absent),
        round(macro_f1, 6),
        round(bal_acc, 6),
        round(acc, 6),
    ])
    detail_lipatan[test_day] = {
        "n_latih": int(np.sum(tr)),
        "n_uji": int(np.sum(va)),
        "kelas_hadir": [label_names[k] for k in present],
        "kelas_absen": absent,
        "macro_f1": float(macro_f1),
        "balanced_accuracy": float(bal_acc),
        "accuracy": float(acc),
    }
    print(
        f"  Lipatan {fold_idx} (uji={test_day}, n={int(np.sum(va))}, "
        f"hadir={len(present)}/12): Macro-F1={macro_f1:.4f}, "
        f"BalAcc={bal_acc:.4f}, Acc={acc:.4f}"
    )

# 5. Latih model final pada seluruh 58 sampel (untuk ekspor ke ESP32-S3)
model_final = Pipeline([
    ("scaler", StandardScaler()),
    ("clf", LogisticRegression(alpha=1.0 / best_C, max_iter=2000, random_state=SEED)),
])
model_final.fit(X, y)
joblib.dump(
    {"pipeline": model_final, "label_names": label_names, "feat_cols": feat_cols},
    HASIL / "model_P1_logreg.pkl",
)

# Simpan metrik agregat out-of-fold per kelas
prec_c, rec_c, f1_c, sup_c = precision_recall_fscore_support(
    y, oof_pred, labels=list(range(len(label_names))), average=None, zero_division=0
)
metrik_json = {
    "dataset": "D1",
    "target": "lab",
    "seed": SEED,
    "best_C": best_C,
    "best_alpha": float(1.0 / best_C),
    "label_names": label_names,
    "cv_kandidat": hasil_per_C,
    "per_hari": detail_lipatan,
    "oof_macro_f1": float(f1_score(y, oof_pred, average="macro", zero_division=0)),
    "oof_balanced_accuracy": float(balanced_accuracy_score(y, oof_pred)),
    "oof_accuracy": float(accuracy_score(y, oof_pred)),
    "oof_per_kelas": {
        label_names[k]: {
            "precision": float(prec_c[k]),
            "recall": float(rec_c[k]),
            "f1": float(f1_c[k]),
            "support": int(sup_c[k]),
        }
        for k in range(len(label_names))
    },
}

with (HASIL / "skor_per_lipatan.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow([
        "lipatan", "hari_uji", "n_latih", "n_uji",
        "jumlah_kelas_hadir", "jumlah_kelas_absen",
        "macro_f1", "balanced_acc", "accuracy",
    ])
    w.writerows(rows_lipatan)

with (HASIL / "matriks_kerancuan.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["aktual\\prediksi"] + label_names)
    for i, name in enumerate(label_names):
        w.writerow([name] + cm_total[i].tolist())

(HASIL / "metrik_P1_logreg.json").write_text(json.dumps(metrik_json, indent=2), encoding="utf-8")
print("\nSelesai! Keluaran tersimpan di folder hasil/.")