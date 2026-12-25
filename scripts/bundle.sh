#!/usr/bin/env bash
# Packs the program, its libraries and its data so it can run on another Linux machine.
set -euo pipefail
D="$(cd "${1:-deps}" && pwd)"; rm -rf bundle; mkdir -p bundle/lib; cp zerohour bundle/; cp -r assets bundle/
cp -L "$D"/x_embree*/lib/libembree4.so.4 "$D"/x_embree*/lib/libtbb.so.12 bundle/lib/
cp -L "$D"/x_oidn*/oidn*/lib/libOpenImageDenoise.so.2 bundle/lib/; for f in "$D"/x_oidn*/oidn*/lib/libOpenImageDenoise_core.so.* "$D"/x_oidn*/oidn*/lib/libOpenImageDenoise_device_cpu.so.*; do [ -e "$f" ] && cp -L "$f" bundle/lib/; done
tar czf bundle.tgz bundle; ls -la bundle/lib; du -sh bundle.tgz
