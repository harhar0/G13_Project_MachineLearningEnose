load "gnuplot/umum.gp"
set terminal pdfcairo font "Helvetica,9" size 15cm,13cm
set output "gbr/matriks_kerancuan.pdf"
L = "ace-0.1 ace-0.1-eth-0.1 ace-0.1-eth-0.3 ace-0.1-eth-1 ace-0.3 ace-0.3-eth-0.1 ace-1 ace-1-eth-0.1 air eth-0.1 eth-0.3 eth-1"
set xrange [-0.5:11.5]
set yrange [11.5:-0.5]
set xtics rotate by 45 right
set for [i=1:12] xtics add (word(L,i) i-1)
set for [i=1:12] ytics add (word(L,i) i-1)
set xlabel "Kelas prediksi"
set ylabel "Kelas aktual"
set palette defined (0 "#FFFFFF", 8 "#6F9FCB")
set cbrange [0:8]
set size ratio 1
plot "dat/matriks_kerancuan.dat" u 1:2:3 w image notitle, \
  "" u 1:2:($3>0 ? sprintf("%d",$3) : "") w labels notitle
