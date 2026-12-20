from pathlib import Path
import json, platform, csv
import joblib
import numpy as np
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    f1_score,
    balanced_accuracy_score,
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)
from muat import muat_d2, BATCH_MONTHS, NAMA_GAS

SEED = 20262027
TRAIN_BATCHES = [1, 2, 3, 4, 5, 6, 7]
TEST_BATCHES = [8, 9, 10]
HASIL = Path("hasil")
HASIL.mkdir(exist_ok=True)

# 1. Catat versi lingkungan untuk reproduktibilitas
(HASIL / "lingkungan.txt").write_text(
    f"python={platform.python_version()}\nnumpy={np.__version__}\n"
    f"scikit-learn={sklearn.__version__}\njoblib={joblib.__version__}\nseed={SEED}\n",
    encoding="utf-8",
)

# 2. Muat data D2
X, y, conc, batch, _ = muat_d2(Path("data/raw/d2"))
tr_mask = np.isin(batch, TRAIN_BATCHES)

# 3. Lingkar dalam: forward expanding-window CV di B1..B7 untuk memilih C
kandidat_C = [0.01, 0.1, 1.0, 10.0]
skor_cv = {}
for c_val in kandidat_C:
    f1s = []
    for val_b in TRAIN_BATCHES[1:]:  # B2..B7
        in_tr = np.isin(batch, [b for b in TRAIN_BATCHES if b < val_b])
        in_va = batch == val_b
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(alpha=1.0 / c_val, max_iter=2000, random_state=SEED)),
        ])
        pipe.fit(X[in_tr], y[in_tr])
        pred = pipe.predict(X[in_va])
        present = sorted(np.unique(y[in_va]).tolist())
        f1s.append(f1_score(y[in_va], pred, labels=present, average="macro", zero_division=0))
    skor_cv[c_val] = float(np.mean(f1s))

best_C = max(skor_cv, key=skor_cv.get)
print("Skor CV dalam (Macro-F1):", skor_cv)
print("best_C =", best_C)

# 4. Latih model garis dasar final pada B1..B7
model_final = Pipeline([
    ("scaler", StandardScaler()),
    ("clf", LogisticRegression(alpha=1.0 / best_C, max_iter=2000, random_state=SEED)),
])
model_final.fit(X[tr_mask], y[tr_mask])
joblib.dump(model_final, HASIL / "model_P2_logreg.pkl")

# 5. Evaluasi pada B8, B9, B10 (sebagai fungsi jarak batch & jarak bulan)
last_tr_month = max(BATCH_MONTHS[max(TRAIN_BATCHES)])
rows_lipatan = []
metrik_json = {"seed": SEED, "best_C": best_C, "cv_dalam": skor_cv, "per_batch": {}}
cm_total = np.zeros((6, 6), dtype=np.int64)

for b_idx, tb in enumerate(TEST_BATCHES, start=1):
    m = batch == tb
    y_true = y[m]
    y_pred = model_final.predict(X[m])
    present = sorted(np.unique(y_true).tolist())
    absent = [NAMA_GAS[k] for k in range(6) if k not in present]

    macro_f1 = f1_score(y_true, y_pred, labels=present, average="macro", zero_division=0)
    bal_acc = balanced_accuracy_score(y_true, y_pred)
    acc = accuracy_score(y_true, y_pred)
    prec_c, rec_c, f1_c, sup_c = precision_recall_fscore_support(
        y_true, y_pred, labels=list(range(6)), zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=list(range(6)))
    cm_total += cm

    jarak_batch = tb - max(TRAIN_BATCHES)
    jarak_bulan_min = min(BATCH_MONTHS[tb]) - last_tr_month
    jarak_bulan_max = max(BATCH_MONTHS[tb]) - last_tr_month

    rows_lipatan.append([
        b_idx, tb, jarak_batch, jarak_bulan_min, jarak_bulan_max,
        round(macro_f1, 6), round(bal_acc, 6), round(acc, 6)
    ])
    metrik_json["per_batch"][f"B{tb}"] = {
        "jarak_batch": jarak_batch,
        "jarak_bulan_min": jarak_bulan_min,
        "jarak_bulan_max": jarak_bulan_max,
        "kelas_absen": absent,
        "macro_f1": float(macro_f1),
        "balanced_accuracy": float(bal_acc),
        "accuracy": float(acc),
        "per_kelas": {
            NAMA_GAS[k]: {
                "precision": float(prec_c[k]),
                "recall": float(rec_c[k]),
                "f1": float(f1_c[k]),
                "support": int(sup_c[k]),
            } for k in range(6)
        },
    }
    print(f"B{tb} (jarak_batch={jarak_batch}, jarak_bulan={jarak_bulan_min}-{jarak_bulan_max}): "
          f"Macro-F1={macro_f1:.4f}, BalAcc={bal_acc:.4f}, Acc={acc:.4f}, absen={absent}")

with (HASIL / "skor_per_lipatan.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lipatan", "batch_uji", "jarak_batch", "jarak_bulan_min", "jarak_bulan_max",
                "macro_f1", "balanced_acc", "accuracy"])
    w.writerows(rows_lipatan)

with (HASIL / "matriks_kerancuan.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["aktual\\prediksi"] + NAMA_GAS)
    for i, gas in enumerate(NAMA_GAS):
        w.writerow([gas] + cm_total[i].tolist())

(HASIL / "metrik_P2_logreg.json").write_text(json.dumps(metrik_json, indent=2), encoding="utf-8")
print("Selesai! Keluaran tersimpan di folder hasil/.")