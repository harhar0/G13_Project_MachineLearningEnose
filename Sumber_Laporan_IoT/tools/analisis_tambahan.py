"""Analisis tambahan saat penyusunan laporan (bukan bagian skrip asli kelompok).
Masukan: dat/vektor_acuan.csv. Keluaran: dat/nested.dat, dat/analisis_tambahan.json,
dat/skor_per_lipatan.dat, dat/matriks_kerancuan.dat"""
import json, numpy as np, pandas as pd, sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, balanced_accuracy_score, accuracy_score

SEED, GRID, K = 20262027, [0.01, 0.1, 1.0, 10.0], 12
d = pd.read_csv("dat/vektor_acuan.csv")
X = d[[f"x_{i}" for i in range(432)]].to_numpy(float)
y, day = d.y_true.to_numpy(), d.day.to_numpy()
days = sorted(set(day))

def fit_pred(tr, te, C):
    m = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000, random_state=SEED))
    return m.fit(X[tr], y[tr]).predict(X[te])

def f1_hadir(t, p):
    return f1_score(t, p, labels=np.unique(t), average="macro", zero_division=0)

def metrik(t, p, f1):
    return [float(f1), float(balanced_accuracy_score(t, p)), float(accuracy_score(t, p))]

oof_fix, oof_nest, rows = y.copy(), y.copy(), []
for n, uji in enumerate(days, 1):
    te, tr = day == uji, day != uji
    skor = {C: np.mean([f1_hadir(y[day == v], fit_pred(tr & (day != v), day == v, C))
                        for v in days if v != uji]) for C in GRID}
    C = max(skor, key=skor.get)
    p = fit_pred(tr, te, C); oof_nest[te] = p
    oof_fix[te] = fit_pred(tr, te, 1.0)
    rows.append([n, uji, C] + metrik(y[te], p, f1_hadir(y[te], p)))

hasil = {"sklearn": sklearn.__version__,
         "oof_C1": metrik(y, oof_fix, f1_score(y, oof_fix, average="macro")),
         "oof_nested": metrik(y, oof_nest, f1_score(y, oof_nest, average="macro")),
         "nested_mean": np.mean([r[3:] for r in rows], 0).tolist(),
         "nested_std": np.std([r[3:] for r in rows], 0).tolist(),
         "lipatan": rows}
json.dump(hasil, open("dat/analisis_tambahan.json", "w"), indent=2)
with open("dat/nested.dat", "w") as f:
    f.write("# lipatan hari C macro_f1 bal_acc acc\n")
    for r in rows: f.write(" ".join(map(str, r)) + "\n")
s = pd.read_csv("dat/skor_per_lipatan.csv")
with open("dat/skor_per_lipatan.dat", "w") as f:
    f.write("# lipatan macro_f1 bal_acc acc nested_macro_f1\n")
    for r, q in zip(s.itertuples(), rows):
        f.write(f"{r.lipatan} {r.macro_f1} {r.balanced_acc} {r.accuracy} {q[3]:.6f}\n")
cm = pd.read_csv("dat/matriks_kerancuan.csv", index_col=0).to_numpy()
with open("dat/matriks_kerancuan.dat", "w") as f:
    f.write("# prediksi aktual jumlah\n")
    for i in range(K):
        for j in range(K): f.write(f"{j} {i} {cm[i,j]}\n")
        f.write("\n")
print(json.dumps(hasil, indent=1))
