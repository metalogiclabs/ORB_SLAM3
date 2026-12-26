#!/usr/bin/env bash
set -euo pipefail
seq=$1
native=$2
estimate=$3
mkdir -p tracks poses monitor
gh run download "$estimate" -n "estimate-$seq" -D monitor
cp monitor/{motion.txt,frames} .
sha256sum -c monitor/lock
if [[ $native != skip ]]; then
  gh run download "$native" -n "native-$seq" -D native
  cmp native/frames frames
  cmp native/source.sha monitor/source.sha
  cp native/trajectory.txt .
fi
if [[ $seq = rpy || $seq = desk || $seq = room || $seq = desk2 ]]; then
  gh run download 51960083160 -p "tracks-1-$seq-*" -D tracks
  if [[ $seq = rpy || $seq = desk2 ]];then
    gh run download 51961332008 -p "tracks-1-$seq-*" -D tracks
  fi
fi
python qualification/claims.py
python qualification/decide.py
sha256sum decisions.json | tee predictions.sha
gh run download "$estimate" -n "scoring-$seq"
python qualification/evaluate.py "$seq"
sha256sum -c predictions.sha
node qualification/recount.js
