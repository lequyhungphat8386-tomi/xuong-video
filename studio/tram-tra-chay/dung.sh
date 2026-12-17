#!/usr/bin/env bash
# Máy dựng kênh Trạm trà & chay Behapy (Remotion, TR-K28). Gọi từ studio/dung_kenh.py:
#   bash studio/tram-tra-chay/dung.sh <kich_ban.json> <video_ra.mp4>
# Giọng Gemini lưu ở kich-ban/.../<ten>/giong.wav: lời không đổi thì không gọi Gemini lại.
set -uo pipefail
kb="$1"; ra="$2"
python -c "import json,sys;sys.exit(0 if 'canh' in json.load(open(sys.argv[1])) else 1)" "$kb" \
  || { echo "bỏ qua $kb (không phải kịch bản Behapy)"; exit 0; }
GOC="$(cd "$(dirname "$0")/../.." && pwd)"
R="$GOC/studio/tram-tra-chay/remotion"
ten=$(basename "$kb" .json)
python "$GOC/studio/tram-tra-chay/tai_nguon.py" "$kb"
if [ ! -d "$R/node_modules/@remotion/cli" ]; then
  (cd "$R" && npm i --no-audit --no-fund --silent remotion @remotion/cli @remotion/fonts react react-dom) || exit 1
fi
mkdir -p /tmp/behapy-props "$(dirname "$ra")"
python "$GOC/studio/tram-tra-chay/dung_behapy.py" "$kb" /tmp/behapy-x.mp4 --props "/tmp/behapy-props/$ten.json" "$R/public" || exit 1
case "$ra" in /*) RA="$ra" ;; *) RA="$PWD/$ra" ;; esac
CPU=$(nproc 2>/dev/null || echo 2)
(cd "$R" && timeout 2400 npx remotion render src/index.ts Behapy "$RA" --props="/tmp/behapy-props/$ten.json" \
   --concurrency="$CPU" --offthreadvideo-cache-size-in-bytes=1000000000 --log=warn) || exit 1
[ -f "$RA" ] && echo "Xong: $RA"
