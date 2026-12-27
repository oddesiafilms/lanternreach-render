#!/bin/bash
# build.sh SCENE -> ./SCENE
O=${OIDN_DIR:-/home/claude/work/lib/oidn-2.3.3.x86_64.linux}
g++ -O${OL:-3} -march=${ARCH:-native} -ffast-math -fopenmp -std=c++17 -DOIDN -DSCENE="\"$1.h\"" -I$O/include cine.cpp -o $1 -L$O/lib -lOpenImageDenoise -lembree4 -Wl,-rpath,$O/lib
