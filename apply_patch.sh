#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "[*] .github/workflows/bot.yml"
mkdir -p .github/workflows
cat > .github/workflows/bot.yml <<'YML'
name: tg-wipe-bot
on:
  workflow_dispatch:
  schedule:
    - cron: "0 */6 * * *"
  push:
    branches: [main]
concurrency:
  group: tg-wipe-bot
  cancel-in-progress: false
permissions:
  actions: write
  contents: read
jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 350
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: restore sessions
        uses: actions/cache@v4
        with:
          path: sessions
          key: sessions-${{ github.run_id }}
          restore-keys: |
            sessions-
      - name: install deps
        run: pip install -r requirements.txt
      - name: write config.py from env
        run: |
          cat > config.py <<'PY'
          import os
          def _get(k, d=""):
              return os.environ.get(k, d)
          API_ID    = int(_get("API_ID", "0"))
          API_HASH  = _get("API_HASH", "")
          BOT_TOKEN = _get("BOT_TOKEN", "")
          CONCURRENCY = int(_get("CONCURRENCY", "4"))
          BASE_DELAY  = float(_get("BASE_DELAY", "0.1"))
          BLOCK_BOTS  = _get("BLOCK_BOTS", "true").lower() == "true"
          MAX_RETRIES = int(_get("MAX_RETRIES", "6"))
          PY
      - name: run bot
        env:
          API_ID: ${{ secrets.API_ID }}
          API_HASH: ${{ secrets.API_HASH }}
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
        run: timeout 20700 python bot.py || true
      - name: save sessions
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: sessions-${{ github.run_id }}
          path: sessions
          if-no-files-found: ignore
          retention-days: 7
      - name: self-restart
        if: always()
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          curl -s -X POST \
            -H "Authorization: Bearer $GH_TOKEN" \
            -H "Accept: application/vnd.github+json" \
            "https://api.github.com/repos/${{ github.repository }}/actions/workflows/bot.yml/dispatches" \
            -d '{"ref":"main"}'
YML

echo "[*] config.py.example"
cat > config.py.example <<'PY'
import os
def _get(key, default=""):
    return os.environ.get(key, default)
API_ID    = int(_get("API_ID", "0"))
API_HASH  = _get("API_HASH", "")
BOT_TOKEN = _get("BOT_TOKEN", "")
CONCURRENCY = int(_get("CONCURRENCY", "4"))
BASE_DELAY  = float(_get("BASE_DELAY", "0.1"))
BLOCK_BOTS  = _get("BLOCK_BOTS", "true").lower() == "true"
MAX_RETRIES = int(_get("MAX_RETRIES", "6"))
PY

echo "[*] .gitignore"
cat > .gitignore <<'GI'
config.py
*.session
*.session-journal
.env
__pycache__/
*.pyc
sessions/
inventory_backup.json
GI

echo "[+] done"
