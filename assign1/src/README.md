# How to run the project

## C++

All of the C++ make commands will do ```make clean``` automatically before compiling and running.

### With PAPI

```make matrixproduct```

### Without PAPI

```make no_papi_matrixproduct```

### Testing the result

```make test_matrixproduct```

(this option also runs without PAPI)

## Java

To run java version:

Compile with: ```javac -d bin matrixproduct.java```

and then run : ```java -cp bin matrixproduct``` 

## Data collection

Run the python script:

```python3 automatic_data_gathering.py```

This python script will generate the data.csv file inside the bin directory.