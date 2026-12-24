"""Membangkitkan nilai.tex, dat/per_kelas.dat, dan dat/kelas_tabel.tex."""
import json, pandas as pd
m = json.load(open("dat/metrik_P1_logreg.json"))
a = json.load(open("dat/analisis_tambahan.json"))
d = pd.read_csv("dat/vektor_acuan.csv")
def i(v, n=4): return f"{v:.{n}f}".replace(".", ",")
P = d[[f"pf32_{k}" for k in range(12)]].to_numpy(); Q = d[[f"pq_{k}" for k in range(12)]].to_numpy()
c = m["cv_kandidat"]["1.0"]
v = dict(
 oofF=i(m["oof_macro_f1"]), oofB=i(m["oof_balanced_accuracy"]), oofA=i(m["oof_accuracy"]),
 meanF=i(c["macro_f1_mean"]), stdF=i(c["macro_f1_std"]), meanB=i(c["bal_acc_mean"]), stdB=i(c["bal_acc_std"]),
 meanA=i(c["acc_mean"]), stdA=i(c["acc_std"]),
 nestF=i(a["oof_nested"][0]), nestB=i(a["oof_nested"][1]), nestA=i(a["oof_nested"][2]),
 nestmF=i(a["nested_mean"][0]), nestsF=i(a["nested_std"][0]),
 probmaks="$%s\\times10^{%d}$" % (f"{abs(P-Q).max()/1e-4:.2f}".replace(".", "{,}"), -4), bedalabel=str(int((d.label_f32 != d.label_q).sum())),
 cocoklatih=str(int((d.label_q == d.y_true).sum())))
open("nilai.tex", "w").write("% DIBANGKITKAN oleh tools/bangkit_nilai.py\n" +
    "".join(f"\\newcommand{{\\{k}}}{{{x}}}\n" for k, x in v.items()))
with open("dat/per_kelas.dat", "w") as f, open("dat/kelas_tabel.tex", "w") as t:
    f.write("# idx kelas f1 support\n")
    for n, k in enumerate(m["label_names"]):
        r = m["oof_per_kelas"][k]
        f.write(f'{n} {k} {r["f1"]:.6f} {r["support"]}\n')
        t.write(f'\\texttt{{{k}}} & {i(r["precision"])} & {i(r["recall"])} & {i(r["f1"])} & {r["support"]}\\\\\n')
with open("dat/kandidat_tabel.tex", "w") as t:
    for k, r in m["cv_kandidat"].items():
        t.write(k.replace(".", ",") + " & " + " & ".join(f'${i(r[x+"_mean"])}\\pm{i(r[x+"_std"])}$'.replace(",", "{,}") for x in ["macro_f1","bal_acc","acc"]) + "\\\\\n")
with open("dat/nested_tabel.tex", "w") as t:
    for n, h, C, f1, b, ac in a["lipatan"]:
        t.write(f'{h} & {str(C).replace(".", ",")} & {i(f1)} & {i(b)} & {i(ac)}\\\\\n')
