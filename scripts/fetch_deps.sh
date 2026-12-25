#!/usr/bin/env bash
# Downloads the two open-source libraries the renderer links against (Embree: ray tracing, OIDN: denoising).
set -euo pipefail
D="${1:-deps}"; mkdir -p "$D"; cd "$D"
get(){ local n="$1" u="$2"; [ -d "x_$n" ] && return 0; curl -fsSL --retry 4 "$u" -o "$n.tgz"; mkdir -p "x_$n"; tar xzf "$n.tgz" -C "x_$n"; rm -f "$n.tgz"; }
get embree-4.3.3.x86_64.linux https://github.com/RenderKit/embree/releases/download/v4.3.3/embree-4.3.3.x86_64.linux.tar.gz
get oidn-2.3.3.x86_64.linux https://github.com/RenderKit/oidn/releases/download/v2.3.3/oidn-2.3.3.x86_64.linux.tar.gz
echo "libraries ready in $D"
