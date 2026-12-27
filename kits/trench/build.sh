#!/bin/bash
O=${OIDN_DIR:-/home/claude/work/lib/oidn-2.3.3.x86_64.linux}
g++ -O3 -march=${ARCH:-native} -ffast-math -fopenmp -std=c++17 -DOIDN -I$O/include trench.cpp -o trench -L$O/lib -lOpenImageDenoise -lembree4 -Wl,-rpath,$O/lib
