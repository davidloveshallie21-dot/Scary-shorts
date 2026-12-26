#!/bin/bash
# renders every missing scene chunk, each in a fresh process, 2 at a time
cd "$(dirname "$0")"
N=$(python3 long4.py nscenes 2>/dev/null | tail -1)
todo=(); for ((i=0;i<N;i++)); do [ -f long4work/s$i.mp4 ] || todo+=($i); done
echo "todo: ${todo[*]}"
printf '%s\n' "${todo[@]}" | xargs -P 2 -I{} sh -c 'python3 long4.py chunk {} >> chunks.log 2>&1 || echo "FAIL {}" >> chunks.log'
echo ALLDONE >> chunks.log
