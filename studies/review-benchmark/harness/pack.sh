#!/bin/bash
# pack.sh close <run> <private> [more dirs]  move finished reviews and judge folders to private, pack it all, delete the originals
# pack.sh open  <run> <private>              unpack private (and the extra dirs) again
set -euo pipefail
cmd=$1 run=$2 priv=$3; tgz=$priv.tar.gz
if [ "$cmd" = close ]; then
  mkdir -p "$priv/done" "$priv/j"
  for k in r j; do
    to=$priv/$([ $k = r ] && echo done || echo j)
    [ -d "$run/$k" ] && find "$run/$k" -mindepth 1 -maxdepth 1 -exec mv -t "$to" {} +
  done
  tar -czPf "$tgz.new" "${@:3}" && tar -tzPf "$tgz.new" >/dev/null
  mv "$tgz.new" "$tgz"; rm -rf -- "${@:3}"
else
  tar -xzPf "$tgz"
fi
