#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
sha256sum -c --quiet SHA256SUMS
python3 -IB checks/verify.py
(cd fields && python3 -IB run.py && python3 -IB dashboard.py)
(cd sampling && python3 -IB checks.py && python3 -IB figure.py && python3 -IB tiny.py && python3 -IB verify_unequal.py)
sha256sum -c --quiet SHA256SUMS
