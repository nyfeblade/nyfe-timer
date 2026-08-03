#!/usr/bin/env bash
# nyfe timer — serve locally so localStorage has a stable origin.
set -euo pipefail
cd "$(dirname "$0")"
PORT="${1:-8787}"
echo "nyfe timer -> http://localhost:$PORT"
exec python3 -m http.server "$PORT" --bind 127.0.0.1
