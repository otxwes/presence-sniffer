#!/usr/bin/env bash
# Record the piece's line-out (board) audio on macOS. Never selects a
# microphone: pass the audio interface's input index explicitly.
#
#   scripts/record-lineout.sh --device 2 --out ~/choir-recordings/run.wav
#   scripts/record-lineout.sh --device 2 --out run.wav --duration 3600
#
# List avfoundation devices:
#   ffmpeg -f avfoundation -list_devices true -i ""
set -euo pipefail

DEVICE=""
OUT=""
DURATION=""

usage() {
  cat >&2 <<'EOF'
usage: record-lineout.sh --device INDEX --out FILE [--duration SECONDS]

  --device    avfoundation audio input index (the audio interface, not a mic)
  --out       output WAV path
  --duration  optional recording length in seconds; omit to record until Ctrl-C
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --device)
      DEVICE="${2:-}"
      shift 2
      ;;
    --out)
      OUT="${2:-}"
      shift 2
      ;;
    --duration)
      DURATION="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "unknown argument: $1" >&2
      usage
      exit 2
      ;;
  esac
done

if [ -z "$DEVICE" ] || [ -z "$OUT" ]; then
  usage
  exit 2
fi

case "$DEVICE" in
  *default*|*Default*|*mic*|*Mic*|*microphone*|*Microphone*|*built-in*|*Built-in*)
    echo "refusing microphone-like device: $DEVICE" >&2
    echo "pass the audio interface's avfoundation audio index instead" >&2
    exit 2
    ;;
esac

if [ -n "$DURATION" ] && ! [[ "$DURATION" =~ ^[0-9]+$ ]]; then
  echo "--duration must be a whole number of seconds" >&2
  exit 2
fi

command -v ffmpeg >/dev/null 2>&1 || {
  echo "ffmpeg not found; install it first (brew install ffmpeg)" >&2
  exit 1
}

mkdir -p "$(dirname "$OUT")"

cmd=(ffmpeg -f avfoundation -i "none:$DEVICE" -ac 2 -ar 48000 -c:a pcm_s24le -n)
if [ -n "$DURATION" ]; then
  cmd+=(-t "$DURATION")
fi
cmd+=("$OUT")

printf 'Selected avfoundation audio device: %s\n' "$DEVICE" >&2
printf 'Recording line-out to: %s\n' "$OUT" >&2
printf 'Command: %s\n' "${cmd[*]}" >&2

"${cmd[@]}"
