load "gnuplot/umum.gp"
set output "gbr/f1_per_kelas.pdf"
set ylabel "F1-score (out-of-fold)"
set yrange [0:1.12]
set xrange [-0.6:11.6]
set xtics rotate by 40 right
set style fill solid 0.8 border -1
set boxwidth 0.65
plot "dat/per_kelas.dat" u 1:3:xtic(2) w boxes lc rgb "#6F9FCB" notitle, \
  "" u 1:($3+0.06):(sprintf("n=%d",$4)) w labels notitle
