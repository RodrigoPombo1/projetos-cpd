# Makefile to build the project

# Parameters
CC = g++
CFLAGS = -Wall -g

BIN = bin/

# Targets
.PHONY: all
all: $(BIN)/matrixproduct $(BIN)/no_papi_matrixproduct $(BIN)/test_matrixproduct

$(BIN)/matrixproduct: matrixproduct.cpp
	$(CC) $(CFLAGS) -o $@ $^ -O2

$(BIN)/no_papi_matrixproduct: no_papi_matrixproduct.cpp
	$(CC) $(CFLAGS) -o $@ $^ -O2

$(BIN)/test_matrixproduct: test_matrixproduct.cpp
	$(CC) $(CFLAGS) -o $@ $^ -O2

.PHONY: matrixproduct
matrixproduct: $(BIN)/matrixproduct
	./$(BIN)/matrixproduct

.PHONY: no_papi_matrixproduct
no_papi_matrixproduct: $(BIN)/no_papi_matrixproduct
	./$(BIN)/no_papi_matrixproduct

# Without PAPI!!!
.PHONY: test_matrixproduct
test_matrixproduct: $(BIN)/test_matrixproduct
	./$(BIN)/test_matrixproduct

.PHONY: clean
clean:
	rm -f $(BIN)/matrixproduct
	rm -f $(BIN)/no_papi_matrixproduct
	rm -f $(BIN)/test_matrixproduct