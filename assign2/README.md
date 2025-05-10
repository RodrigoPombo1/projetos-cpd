# Sensor Data Collection System

This project implements a client-server application for collecting sensor readings and providing statistics on these readings upon demand.

## Features
- UDP implementation (Week 7)
- TCP implementation with exponential backoff (Week 8)
- Multithreaded TCP implementation (Week 9)
- Sensor data collection and statistics

## Compilation

Compile all Java files:
```
javac *.java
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

## Multithreaded Version (Week 9)

### Running the Multithreaded Server
```
java MultithreadedServer 8888 5 500
```
Where:
- `8888` is the port number
- `5` is the number of sensors to manage
- `500` is the simulated I/O delay in milliseconds (optional, default is 500ms)

### Client Operations with Multithreaded Server

The multithreaded server uses the same TCP client:
```
java TCPClient localhost 8888 put 0 25.5
```

```
java TCPClient localhost 8888 get 0
```

### Testing Multithreaded Performance

To demonstrate the advantage of multithreading, open multiple terminal windows and run client commands simultaneously. The multithreaded server will handle each request concurrently, while a single-threaded server would process them sequentially.

Example test:
1. Start the multithreaded server with a 2000ms delay:
   ```
   java MultithreadedServer 8888 5 2000
   ```

2. Open multiple terminals and run commands simultaneously:
   ```
   java TCPClient localhost 8888 get 0
   ```

3. Observe how the server handles multiple requests concurrently.


LATEST UPDATE: initial chat system with user authentication

1. Compile the Java Files
```javac *.java```

2. Run the Chat Server
```java ChatServer 12345```

3. Run the Chat Client
```java ChatClient 12345```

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
- `MultithreadedServer.java`: Multithreaded TCP server implementation