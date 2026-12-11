#!/bin/sh
# Opens the csf-verify page in your web browser (macOS and Linux).
# Run it from a terminal: ./csf-verify-ui.sh   (stop with Ctrl+C)
# It needs uv, or Python 3.11 or newer. If neither is installed it says where to get them.
set -e
here=$(cd "$(dirname "$0")" && pwd)

if command -v uv >/dev/null 2>&1; then
  exec uv run --project "$here" csf-verify ui "$@"
fi

for py in python3.13 python3.12 python3.11 python3 python; do
  if command -v "$py" >/dev/null 2>&1 &&
     "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    venv="$here/.venv-ui"
    if [ ! -x "$venv/bin/csf-verify" ]; then
      echo "First run: installing csf-verify into $venv (one time, about a minute)..."
      "$py" -m venv "$venv"
      "$venv/bin/python" -m pip install --quiet "$here"
    fi
    exec "$venv/bin/csf-verify" ui "$@"
  fi
done

cat >&2 <<'MSG'
csf-verify needs Python 3.11 or newer, and it was not found on this computer.

Install one of these, then run this script again:
  - Python: https://www.python.org/downloads/
  - uv (installs the right Python for you): https://docs.astral.sh/uv/getting-started/installation/
MSG
exit 1
