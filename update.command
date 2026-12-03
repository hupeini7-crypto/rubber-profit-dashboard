#!/bin/zsh
set -e
cd "${0:A:h}"
PY=/Users/hupeini/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
if [[ ! -x "$PY" ]]; then
  PY=python3
fi
"$PY" -c 'import pandas, numpy, openpyxl' || {
  echo '缺少 pandas、numpy 或 openpyxl；请先配置 Python 环境。' >&2
  exit 1
}
exec "$PY" deploy.py
