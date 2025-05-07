# Sensor Data Collection System

This project implements a client-server application for collecting sensor readings and providing statistics on these readings upon demand.

## Features
- UDP implementation (Week 7)
- TCP implementation with exponential backoff (Week 8)
- Sensor data collection and statistics

## Compilation

Compile all Java files:
```
javac Sensor.java Server.java Client.java TCPServer.java TCPClient.java
```

## UDP Version (Week 7)

### Running the UDP Server
```
java Server 8888 5
```
Where:
- `8888` is the port number
- `5` is the number of sensors to manage

### UDP Client Operations

Send data with a client:
```
java Client localhost 8888 put 0 25.5
```

Get statistics with a client:
```
java Client localhost 8888 get 0
```

## TCP Version (Week 8)

### Running the TCP Server
```
java TCPServer 8888 5
```
Where:
- `8888` is the port number
- `5` is the number of sensors to manage

### TCP Client Operations

Send data with a TCP client:
```
java TCPClient localhost 8888 put 0 25.5
```

Get statistics with a TCP client:
```
java TCPClient localhost 8888 get 0
```

The TCP client implements exponential backoff to handle server unavailability. It will attempt to connect multiple times with increasing intervals between attempts.

## Protocol
The application protocol uses simple text-based messages:

- Put operation: `put <sensor_id> <value>`
- Get operation: `get <sensor_id>`
- Get response: `RESULT <sensor_id> <average>`

## Classes
- `Sensor.java`: Represents a sensor and manages its readings and statistics
- `Server.java`: UDP server implementation
- `Client.java`: UDP client implementation
- `TCPServer.java`: TCP server implementation
- `TCPClient.java`: TCP client implementation with exponential backoff