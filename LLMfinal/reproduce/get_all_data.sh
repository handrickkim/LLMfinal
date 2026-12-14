#!/usr/bin/env bash
# Download every Release asset (no GitHub login), verify, decrypt, restore and check all data and models.
# usage (from LLMfinal/):  bash reproduce/get_all_data.sh DL DATA [PASSWORD_FILE]
#   DL   : download folder (about 56 GB)      DATA : restore folder (about 56 GB)
#   PASSWORD_FILE : file holding the decryption password; if omitted the password is asked once (not echoed)
# needs: python3 (3.8+), openssl (1.1.1+ / 3.x), tar
set -euo pipefail
DL=${1:?download folder}; DATA=${2:?restore folder}; PW=${3:-}
mkdir -p "$DL" "$DATA"; DL=$(cd "$DL" && pwd); DATA=$(cd "$DATA" && pwd)
if [ -n "$PW" ]; then PW="$(cd "$(dirname "$PW")" && pwd)/$(basename "$PW")"; fi
cd "$(dirname "$0")/.."
python3 reproduce/repro.py fetch   --release "$DL"                    # each asset vs reproduce/RELEASE_SHA256SUMS.txt
python3 reproduce/repro.py restore --release "$DL" --data "$DATA" ${PW:+--password-file "$PW"}   # decrypt -> part SHA -> extract -> member SHA
python3 reproduce/repro.py verify-data --data "$DATA" --release "$DL"
mkdir -p "$DATA/public_records" && cat "$DL"/LLMfinal_public_records.tar.part* | tar -xf - -C "$DATA/public_records"
echo "done: data, models and the original 39-slide deck are in $DATA"
