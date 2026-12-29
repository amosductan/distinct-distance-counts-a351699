# usage: big.sh LOG PROCS PARTS "n k M" ...   resumable: parts already in LOG are skipped, so run it again to fill gaps
# One writer: parallel appends to a file on the Windows drive lost lines on 28 Dec.
cd "$(dirname "$0")"; L=$1; PR=$2; PA=$3; shift 3; touch $L
for c in "$@"; do for ((i=0;i<PA;i++)); do set -- $c; grep -q "^$1 $2 $3 part $i/$PA raw [0-9]* div [0-9]* count [0-9]* rem [0-9]* nodes [0-9]* t [0-9]*$" $L || echo "$c $i $PA"; done; done |
 xargs -P $PR -L1 bash -c 'o=$(nice -n 19 ~/gc/count $0 $1 $2 $3 $4) && echo "$o t $(date +%s)"' | while IFS= read -r l; do echo "$l" >> $L; done
