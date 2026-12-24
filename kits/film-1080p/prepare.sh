#!/bin/bash
# Runs once: gets the textures and paintings, builds the programs, works out the rooms' lighting, packs it all for the other machines.
set -e; K="$(cd "$(dirname "$0")" && pwd)"; mkdir -p /home/claude/rt; cp -r "$K/lr" /home/claude/; cd /home/claude/rt
curl -sSfL --retry 3 -o e.tgz https://github.com/RenderKit/embree/releases/download/v4.4.0/embree-4.4.0.x86_64.linux.tar.gz; mkdir -p embree; tar xzf e.tgz -C embree; rm e.tgz; [ -d embree/include ] || { mv embree/*/* embree/; }; ls embree embree/lib
cd /home/claude/lr/real; python3 fetch.py; python3 pack.py | tail -1; python3 por/bake.py | tail -1; sha256sum -c "$K/expected.sha256"
unxz -f run/dome2.tex.xz; ln -sf ../por/port_real.bake run/port2.bake
# the same instructions on every machine, so every machine draws exactly the same picture
C="-O3 -march=x86-64-v3 -mtune=generic -mrecip=none -ffast-math -std=c++17 -w"; E="-I/home/claude/rt/embree/include -L/home/claude/rt/embree/lib -Wl,-rpath,/home/claude/rt/embree/lib"; Q="-lembree4 -ltbb -lpthread"; SO="-fPIC -shared -fvisibility=hidden"
g++ -DHALLMODE $C $E -o h5 hall_r5.cpp $Q & g++ -DHALLMODE $C $E -o h11 hall_r11.cpp $Q & g++ -DHALLMODE $C $SO $E -o fr_obs.so fr_obs.cpp $Q & g++ -DHALLMODE $C $SO $E -o fr_obs_i.so fr_obs_i.cpp $Q & wait
g++ $C $SO $E -o fr_ext.so fr_ext.cpp $Q & g++ $C $SO $E -o fr_ext_i.so fr_ext_i.cpp $Q & g++ -O2 -o fr_finale fr_finale.cpp -ldl & g++ -O2 -o fr_intro fr_intro.cpp -ldl & wait
g++ $C $E -o out out.cpp $Q & g++ $C $SO $E -o fr_gate.so fr_gate.cpp $Q & g++ -DHALLMODE $C $SO $E -o fr_hall5.so fr_hall5.cpp $Q & g++ -O2 -o fr_gatefilm fr_gatefilm.cpp -ldl & wait; ls -la h5 h11 out fr_gatefilm fr_finale fr_intro *.so
mkdir -p /tmp/w; time ./h5 still 160 90 1 5 /tmp/w/a.ppm 2>&1 | tail -1; ./fr_gatefilm still 160 90 1 19 /tmp/w/g.ppm 2>&1 | tail -1; cd run; time ../h11 still 160 90 1 50 /tmp/w/b.ppm 2>&1 | tail -1; ls -la . ../../hall/*.bake; cd ..
rm -rf tex mod por/img; tar -C /home/claude -cf - lr rt | zstd -3 -T0 -q -o /tmp/kit.tar.zst; ls -la /tmp/kit.tar.zst
