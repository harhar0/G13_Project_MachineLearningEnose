#!/bin/sh
# Satu perintah: sh buat.sh
set -e
export LC_ALL=C.UTF-8
python3 tools/analisis_tambahan.py >/dev/null 2>&1
python3 tools/bangkit_nilai.py
for g in skor_per_lipatan matriks_kerancuan f1_per_kelas; do gnuplot gnuplot/$g.gp; done
pdflatex -interaction=nonstopmode -no-shell-escape laporan.tex >/dev/null
bibtex laporan >/dev/null
pdflatex -interaction=nonstopmode -no-shell-escape laporan.tex >/dev/null
pdflatex -interaction=nonstopmode -no-shell-escape laporan.tex >/dev/null
