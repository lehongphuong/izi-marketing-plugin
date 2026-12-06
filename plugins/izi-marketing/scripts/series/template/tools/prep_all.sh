#!/bin/sh
# tools/images.txt → img/<name>.png: library drawings (episode.json "library"/raw/<raw>.png, drawn once for the series) printed as
# screentone at display size by tools/prep.py. A raw name with a '/' is a path relative to the episode (e.g. src/x_fixed.png).
# A missing drawing is reported and skipped (film.js shows the animatic placeholder).
HERE=$(cd "$(dirname "$0")/.." && pwd); cd "$HERE" || exit 1
PY=${PY:-"${LIB:-$HOME/lemo-opuscar}/.venv/bin/python"}
LIBR=$(python3 -c 'import json,os,sys; e=json.load(open("episode.json")); print(os.path.normpath(os.path.join(sys.argv[1], e.get("library") or "../../series/library", "raw")))' "$HERE")
mkdir -p img
miss=0
grep -v '^[[:space:]]*#' tools/images.txt | sed 's/#.*//' | while read -r name raw args; do
  [ -n "$name" ] || continue
  case "$raw" in */*) f="$HERE/$raw" ;; *) f="$LIBR/$raw.png" ;; esac
  if [ ! -s "$f" ]; then echo "prep_all: missing $f (placeholder in the film)" >&2; continue; fi
  # shellcheck disable=SC2086
  "$PY" tools/prep.py "$f" "$name" $args >/dev/null || { echo "prep_all: prep.py failed for $name" >&2; exit 1; }
done
