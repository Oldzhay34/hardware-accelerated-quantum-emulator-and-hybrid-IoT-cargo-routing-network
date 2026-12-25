#!/usr/bin/env bash
# Komut arayuzunun C-sim hedefi (agent/komut.py cagirir). Vitis GEREKMEZ.
#   bash hls/komut_csim.sh <girdi.words> <cikti>
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
EXE=hls/build/komut_kos
mkdir -p hls/build
# Kaynaklardan biri ikiliden yeniyse derle: bayat ikili sessizce eski
# cekirdegi olcerdi.
if [ ! -x "$EXE" ] || [ -n "$(find hls/src hls/tb/komut_kos.cpp hls/tb/ap_fixed_mock.hpp hls/komut_csim.sh -newer "$EXE" -print -quit)" ]; then
    g++ -std=c++17 -O2 -DQIR_NO_VITIS -DQIR_N_QUBITS=16 -Ihls/src -Ihls/tb \
        hls/tb/komut_kos.cpp hls/src/qir_kernel.cpp -o "$EXE.$$"
    mv "$EXE.$$" "$EXE"
fi
"$EXE" "$1" "$2"
