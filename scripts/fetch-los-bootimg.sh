#!/usr/bin/env bash
# Fetch the boot.img from the latest LineageOS 24.0 apollon build.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:-$ROOT/.work/los24-boot.img}
API=${LOS_API_URL:-https://download.lineageos.org/api/v2/devices/apollon/builds}
MIRROR_BASE=${LOS_MIRROR_BASE:-https://mirrors.zju.edu.cn/lineage-rom}
mkdir -p "$(dirname "$OUT")"

meta=$(mktemp)
trap 'rm -f "$meta"' EXIT
curl -fsSL --retry 3 "$API" -o "$meta"
read -r url sha filepath < <(python3 - "$meta" <<'PY'
import json, sys
builds = json.load(open(sys.argv[1]))
for build in builds:
    if build.get("version") != "24.0":
        continue
    for f in build.get("files", []):
        if f.get("filename") == "boot.img":
            print(f["url"], f["sha256"], f["filepath"])
            raise SystemExit
raise SystemExit("no LOS24 boot.img found")
PY
)

verify() {
	echo "$sha  $OUT" | sha256sum -c -
}

echo "LOS24 boot.img: $url"
if curl -fsSL --retry 3 "$url" -o "$OUT" && verify; then
	exit 0
fi

fallback="$MIRROR_BASE$filepath"
echo "Official mirror failed; trying $fallback"
curl -fsSL --retry 3 "$fallback" -o "$OUT"
verify
