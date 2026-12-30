#!/usr/bin/env bash
# 本地 stdout 通道（无外部依赖，适合 dry-run 与测试）
set -euo pipefail
echo "[$(date '+%F %T')] ${1:?title}: ${2:?content} (${3:-markdown})"
