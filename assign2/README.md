## Compilation
```
javac Sensor.java Server.java Client.java
```

## Running the Server
```
java Server 8888 5
```

## Client Operations

### Send data with a client
```
java Client localhost 8888 put 0 25.5
```

### Get statistics with a client
```
java Client localhost 8888 get 0
```