#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if (( $# < 2 || $# > 3 )); then
  echo "Usage: $0 /path/to/benchmark-shards /path/to/new-run-dir [/path/to/model.qpr8]" >&2
  exit 2
fi
shards="$(realpath "$1")"
run="$(realpath -m "$2")"
args=()
if (( $# == 3 )); then args=("$(realpath "$3")"); fi
mkdir "$run"
cp -a "$root/data/." "$run/"
mkdir "$run/project_sources"
for f in "$shards"/*.safetensors; do ln -s "$f" "$run/project_sources/"; done
cd "$run"
bash reproduce.sh "${args[@]}"
