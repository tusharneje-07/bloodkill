#!/bin/sh
set -eu

ROOT=${1:-.}
export PATH="$HOME/.blood/bin:$PATH"

printf '%s\n' "BloodKill discovery benchmark"
printf 'root=%s\n' "$ROOT"
command -v blood >/dev/null
/usr/bin/time -p blood run --release -- --path "$ROOT" --no-tui >/dev/null
