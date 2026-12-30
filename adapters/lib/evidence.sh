#!/usr/bin/env bash
# 证据落盘：统一 artifacts/verify-<date>/ 目录、manifest 与校验值。
#   evidence.sh record <dir> <file> <note>
#   evidence.sh manifest <dir>
set -euo pipefail
cmd="${1:-}"; shift || true
case "$cmd" in
  record)
    dir="${1:?dir}"; file="${2:?file}"; note="${3:-}"
    mkdir -p "$dir"; cp "$file" "$dir/"
    sha=$(shasum -a 256 "$dir/$(basename "$file")" | awk '{print $1}')
    printf '{"ts":"%s","file":"%s","sha256":"%s","note":"%s"}\n' "$(date -u +%FT%TZ)" "$(basename "$file")" "$sha" "$note" >> "$dir/manifest.jsonl" ;;
  manifest)
    dir="${1:?dir}"; jq -s '.' "$dir/manifest.jsonl" ;;
  *) echo "用法: $0 {record <dir> <file> <note>|manifest <dir>}" >&2; exit 2 ;;
esac
