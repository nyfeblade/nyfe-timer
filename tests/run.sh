#!/usr/bin/env bash
# Behavior tests for nyfe timer. Builds throwaway copies of index.html with a stubbed
# clock, drives them in headless Chrome, prints PASS/FAIL.
#
#   ./tests/run.sh
set -euo pipefail
cd "$(dirname "$0")/.."

BROWSER="${BROWSER:-$(command -v google-chrome || command -v chromium || command -v microsoft-edge)}"
PORT="${PORT:-8899}"

python3 tests/build.py
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null || true; rm -f _t1.html _t2.html' EXIT
sleep 1

fail=0
for page in _t1.html _t2.html; do
  out=$("$BROWSER" --headless --disable-gpu --no-sandbox --virtual-time-budget=4000 \
        --dump-dom "http://127.0.0.1:$PORT/$page" 2>/dev/null \
    | python3 -c 'import sys,re,html;d=sys.stdin.read();m=re.search(r"<pre id=\"results\">(.*?)</pre>",d,re.S);print(html.unescape(m.group(1)) if m else "NO RESULTS - app threw during init")')
  echo "$out"
  grep -q "FAIL\|NO RESULTS" <<<"$out" && fail=1
done

echo
[ "$fail" = 0 ] && echo "all green" || { echo "FAILURES"; exit 1; }
