cd "$(dirname "$0")"; mkdir -p ~/gc; gcc -O3 -march=native -o ~/gc/count count.c || exit 1
while read n row; do k=0; for M in $row; do k=$((k+1)); timeout 60 ~/gc/count $n $k $M || echo "$n $k $M TIMEOUT"; done; done <<'R'
3 2 3 3
4 3 4 4 4
5 3 4 4 5 5
6 3 4 5 5 5 6
7 4 5 5 6 6 6 7
8 4 5 5 6 7 7 7 7
9 4 5 6 6 7 7 8 8 8
10 4 6 6 7 7 8 8 8 9 9
11 4 6 6 7 8 8 8 9 9 9 10
R
