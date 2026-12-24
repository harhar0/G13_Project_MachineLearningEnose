load "gnuplot/umum.gp"
set output "gbr/skor_per_lipatan.pdf"
set xlabel "Lipatan validasi silang (hari uji)"
set ylabel "Skor (0-1)"
set yrange [0:1]
set xrange [0.8:4.2]
set xtics ("1 (day-1)" 1, "2 (day-2)" 2, "3 (day-3)" 3, "4 (day-4)" 4)
set grid ytics lc rgb "#D6DBE1"
set key outside top center horizontal
plot "dat/skor_per_lipatan.dat" u 1:2 w lp lw 2 pt 7 dt 1 lc rgb "#265C91" t "Macro-F1", \
  "" u 1:3 w lp lw 2 pt 5 dt 2 lc rgb "#964B00" t "Balanced accuracy", \
  "" u 1:4 w lp lw 2 pt 9 dt 4 lc rgb "#185636" t "Akurasi", \
  "" u 1:5 w lp lw 2 pt 11 dt 5 lc rgb "#462D6E" t "Macro-F1 (bersarang)"
