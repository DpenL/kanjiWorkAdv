#!/usr/bin/env bash
# Upload every room on the ship list (maps/ROOMS.txt) to the kanji-commons world.
#
# Usage:   tools/upload.sh <map-storage endpoint> [public address of the upload folder]
# Example: tools/upload.sh https://<your map-storage endpoint>/
#
# - The endpoint comes from admin.workadventu.re -> Developers -> API keys / Zapier (with kanji-commons selected).
# - The API key is read from MAP_STORAGE_API_KEY, or asked for without echoing. Never pass it as an argument.
# - Rooms go into the folder "kc" of the world, so other maps (such as the sci-fi office) stay untouched.
# - Our own Japanese pieces need the public address of that folder. By default it is "<endpoint>/kc".
#   If the Japanese furniture is missing after the upload, open a room, look up the address of its .wam file
#   (browser developer tools, Network tab), and run again with everything before "/maps/" as the second argument.
# - Needs Node.js and Python 3. Set DRY_RUN=1 to build without uploading.
set -euo pipefail

ENDPOINT="${1:?usage: tools/upload.sh <map-storage endpoint> [public address of the upload folder]}"
DIR="kc"
BASE="${2:-${ENDPOINT%/}/$DIR}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAGE="$(dirname "$ROOT")/kc-deploy"

cd "$ROOT"
[ -d node_modules ] || npm ci --no-audit --no-fund
python3 -I tools/check_world.py
node tools/test_room_script.mjs
python3 -I tools/stage.py --storage-base "$BASE" --out "$STAGE"

if [ "${DRY_RUN:-}" = "1" ]; then
    echo "Dry run: built into $STAGE/dist, nothing uploaded. Furniture collection address: $BASE/kc-jp-entities/collection.json"
    exit 0
fi

if [ -z "${MAP_STORAGE_API_KEY:-}" ]; then
    read -r -s -p "Map-storage API key (not shown): " MAP_STORAGE_API_KEY
    echo
fi
export MAP_STORAGE_API_KEY
cd "$STAGE"
npx upload-wa-map -u "$ENDPOINT" -d "$DIR"
echo
echo "Uploaded. Next: mark each room 'live' in maps/ROOMS.txt, so later uploads keep edits made in the browser."
