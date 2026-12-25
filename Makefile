DEPS?=$(CURDIR)/deps
EMB=$(DEPS)/x_embree-4.3.3.x86_64.linux
OID=$(DEPS)/x_oidn-2.3.3.x86_64.linux/oidn-2.3.3.x86_64.linux
CXX=g++
ARCH?=native
CXXFLAGS=-std=c++20 -O3 -march=$(ARCH) -ffast-math -fno-finite-math-only -Wall -Wno-misleading-indentation -Wno-unused-function -Wno-unused-variable -I$(EMB)/include -I$(OID)/include
LDFLAGS=-L$(EMB)/lib -L$(OID)/lib -Wl,-rpath,$(EMB)/lib -Wl,-rpath,$(OID)/lib -lembree4 -lOpenImageDenoise -l:libtbb.so.12 -lpthread
SRC=$(shell find src -name '*.cpp')
OBJ=$(SRC:%.cpp=build/%.o)
zerohour: $(OBJ)
	$(CXX) -o $@ $^ $(LDFLAGS)
build/%.o: %.cpp $(shell find src -name '*.h')
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -c -o $@ $<
