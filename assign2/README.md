# Sensor Data Collection System

This project implements a client-server application for collecting sensor readings and providing statistics on these readings upon demand.

## Features
- UDP implementation (Week 7)
- TCP implementation with exponential backoff (Week 8)
- Multithreaded TCP implementation (Week 9)
- Sensor data collection and statistics

## Compilation

Compile all Java files on the root:
```
javac -cp "lib/json.jar" -d bin src/*.java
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
```
javac -cp "lib/json.jar" -d bin src/*.java
```

2. Run the Chat Server 
```
java ChatServer 12345
```

3. Run the Chat Client
```
java ChatClient 12345
```

## LATEST UPDATE: Initial Chat System with User Authentication

1. **Compile the Java Files**

In the root of the project (inside the assign2 directory):

**Windows version**
```cmd
compile.bat
```
or
```cmd
javac -cp "lib\json.jar" -d bin src\*.java
```
**Linux/Mac version**
```bash
./compile.sh
```
or
```bash
javac -cp "lib/json.jar" -d bin src/*.java
```



2. **Run the Chat Server** 

In the root of the project (inside the assign2 directory):

**Windows version**
```cmd
run_server.bat
```
or
```cmd
java -cp "bin;lib/json.jar" ChatServer 12345
```
**Linux/Mac version**
```bash
./run_server.sh
```
or
```bash
java -cp "bin:lib/json.jar" ChatServer 12345
```

3. **Run the Chat Client**

In the root of the project (inside the assign2 directory):

**Windows version**
```cmd
run_client.bat
```
or
```cmd
java -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin;lib/json.jar" ChatClient
```
**Linux/Mac version**
```bash
./run_client.sh
```
or
```bash
java -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin:lib/json.jar" ChatClient
```

4. **Testing the Chat System**

Run in separate terminals.  The client is currently hardcoded to authenticate as user "pombo" with password "password123". To test with different users (e.g., "gueno"), modify `ChatClient.java` to change the authentication command (e.g., `AUTH gueno securepass`), recompile, and run.

**Example Test Scenario**:
1. Start the chat server:

In the root of the project (inside the assign2 directory):

**Windows version**
```cmd
run_server.bat
```
**Linux/Mac version**
```bash
./run_server.sh
```

- Expected: Server starts and listens on port 12345.

2. Open a terminal and run the first client (user: pombo):

In the root of the project (inside the assign2 directory):

Windows version
```cmd
run_client.bat
```
**Linux/Mac version**
```bash
./run_client.sh
```

- Expected: Authenticates as "pombo" and shows `AUTH_SUCCESS <token>`.
- Send: `LIST_ROOMS`
  - Expected: `ROOMS ` (empty initially).
- Send: `CREATE_ROOM testroom`
  - Expected: `CREATED testroom`.
- Send: `JOIN_ROOM testroom`
  - Expected: `JOINED testroom` and `[pombo enters the room]`.
- Send: `SEND_MESSAGE Hello`
  - Expected: `pombo: Hello`.

3. Open another terminal so we can authenticate as "gueno" by running:

**Windows version**
```cmd
run_client.bat
```
**Linux/Mac version**
```bash
./run_client.sh
```

- Expected: Authenticates as "gueno" and shows `AUTH_SUCCESS <token>`.
- Send: `LIST_ROOMS`
  - Expected: `ROOMS testroom`.
- Send: `JOIN_ROOM testroom`
  - Expected: `JOINED testroom` and `[gueno enters the room]` (both clients see this).
- Send: `SEND_MESSAGE Hi pombo`
  - Expected: Both clients see `gueno: Hi pombo`.

4. Test multi-user interaction:
- From the first client, send: `SEND_MESSAGE Hi gueno`
  - Expected: Both clients see `pombo: Hi gueno`.
- From the first client, send: `JOIN_ROOM anotherroom`
  - Expected: `JOINED anotherroom`, `[pombo enters the room]` in "anotherroom", and `[pombo leaves the room]` in "testroom" (second client sees the leave message).

5. Test error cases:
- From the second client, send: `JOIN_ROOM nonexistent`
  - Expected: `ERROR Room does not exist`.
- Send: `SEND_MESSAGE Test` without joining a room:
  - Expected: `ERROR Not in a room`.

## Testing Fault Tolerance

This section demonstrates the fault tolerance feature, including authentication, room creation, disconnection, reconnection with a valid token, and handling of invalid tokens.

1. **Compile the Project**
   - In Terminal 1:

   cd ~/Gitlab/g12/assign2/src
  javac -cp "../lib/json.jar" -d ../bin ChatClient.java ClientHandler.java ChatServer.java PasswordHasher.java Room.java Session.java UserDatabase.java


2. **Start the Server**
- In Terminal 1:

cd ~/Gitlab/g12/assign2/bin
java -cp ".:../lib/json.jar" ChatServer 12345


3. **Run Client 1 ("pombo")**
- In Terminal 2:

cd ~/Gitlab/g12/assign2/bin
java -cp ".:../lib/json.jar" ChatClient

- Enter:
pombo
password123
CREATE_ROOM testroom
JOIN_ROOM testroom
SEND_MESSAGE Olá, estou aqui!


4. **Run Client 2 ("gueno")**
- In Terminal 3:

cd ~/Gitlab/g12/assign2/bin
java -cp ".:../lib/json.jar" ChatClient

- Enter:
gueno
securepass
JOIN_ROOM testroom
SEND_MESSAGE Olá, pombo!


5. **Test Disconnection**

- In Terminal 2, press `Ctrl+C` to disconnect "pombo".

6. **Test Reconnection with Valid Token**
- Edit `src/ChatClient.java` to set the token from step 3 (e.g., `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`):

private static String token = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx";

- In Terminal 2:

cd ~/Gitlab/g12/assign2/src
javac -cp "../lib/json.jar" -d ../bin ChatClient.java
cd ~/Gitlab/g12/assign2/bin
java -cp ".:../lib/json.jar" ChatClient

- Enter:

SEND_MESSAGE Olá de novo!


7. **Test Invalid Token**
- Edit `src/ChatClient.java` to set an invalid token:


private static String token = "invalido";

- In Terminal 2:

cd ~/Gitlab/g12/assign2/src
javac -cp "../lib/json.jar" -d ../bin ChatClient.java
cd ~/Gitlab/g12/assign2/bin
java -cp ".:../lib/json.jar" ChatClient

- Enter:

pombo
password123
JOIN_ROOM testroom
SEND_MESSAGE Olá, voltei!


8. **Stop the Server**

- In Terminal 1, press `Ctrl+C` to stop the server.



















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
biscoito