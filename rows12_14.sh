cd "$(dirname "$0")"; run(){ nice -n 19 ~/gc/count $1 $2 $3; }; export -f run
{ k=0; for M in 5 6 7 7 8 9 9 9 9 10 10 10; do k=$((k+1)); echo 12 $k $M; done
k=0; for M in 5 6 7 8 8 9 9 10 10 10 10 11 11; do k=$((k+1)); echo 13 $k $M; done
k=0; for M in 5 7 7 8 9 9 9 10 10 10; do k=$((k+1)); echo 14 $k $M; done; } | xargs -P 2 -L1 bash -c 'run $0 $1 $2' > rows12_14.log 2>&1
echo DONE >> rows12_14.log
