#!/bin/bash
# Draws public/poster.png (the picture for a browser without WebGL and for link previews) from the page itself.
#   tools/poster.sh
# It builds the site, serves dist/ on a local port, and takes one picture with a headless Chromium.
# Needs a Chromium from Playwright (npx playwright-core install chromium). Tools go into tools/work/shots.
set -euo pipefail
SITE="$(cd "$(dirname "$0")/.." && pwd)"
SHOTS="$SITE/tools/work/shots"
PORT="${PORT:-4179}"
BIN="$(ls -d "$HOME"/Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app/Contents/MacOS/* 2>/dev/null | sort | tail -n 1 || true)"
[ -n "$BIN" ] || { echo 'no Playwright Chromium found: run npx playwright-core install chromium' >&2; exit 1; }
mkdir -p "$SHOTS"
if [ ! -d "$SHOTS/node_modules/playwright-core" ]; then
  echo '{"name":"shots","private":true,"type":"module"}' > "$SHOTS/package.json"
  ( cd "$SHOTS" && npm install --no-audit --no-fund playwright-core )
fi
cp "$SITE/tools/poster.mjs" "$SHOTS/poster.mjs"
( cd "$SITE" && npm run build > /dev/null )
( cd "$SITE" && exec npx vite preview --port "$PORT" --strictPort > "$SHOTS/preview.log" 2>&1 ) &
PID=$!
trap 'kill $PID 2>/dev/null || true' EXIT
for _ in $(seq 1 40); do curl -s -o /dev/null "http://localhost:$PORT/" && break; sleep 0.25; done
node "$SHOTS/poster.mjs" "http://localhost:$PORT/" "$SITE/public/poster.png" "$BIN"
