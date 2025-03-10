# Makefile to build the project

# Parameters
CC = g++
CFLAGS = -Wall -g -fopenmp

BIN = bin/

# Targets
.PHONY: all
all: clean $(BIN)/matrixproduct $(BIN)/no_papi_matrixproduct $(BIN)/test_matrixproduct

$(BIN)/matrixproduct: matrixproduct.cpp
	$(CC) -o $@ $^ -O2 -lpapi -fopenmp

$(BIN)/no_papi_matrixproduct: no_papi_matrixproduct.cpp
	$(CC) $(CFLAGS) -o $@ $^ -O2

$(BIN)/test_matrixproduct: test_matrixproduct.cpp
	$(CC) $(CFLAGS) -o $@ $^ -O2

.PHONY: matrixproduct
matrixproduct: clean $(BIN)/matrixproduct
	./$(BIN)/matrixproduct

.PHONY: no_papi_matrixproduct
no_papi_matrixproduct: clean $(BIN)/no_papi_matrixproduct
	./$(BIN)/no_papi_matrixproduct

# Without PAPI!!!
.PHONY: test_matrixproduct
test_matrixproduct: clean $(BIN)/test_matrixproduct
	./$(BIN)/test_matrixproduct

.PHONY: clean
clean:
	rm -f $(BIN)/matrixproduct
	rm -f $(BIN)/no_papi_matrixproduct
	rm -f $(BIN)/test_matrixproduct