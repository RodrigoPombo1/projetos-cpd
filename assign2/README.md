# Distributed Systems Chat System

Java-based client-server chat system using TCP for CPD 2024/2025. Supports user authentication, chat rooms, AI rooms with Ollama, and fault-tolerant reconnection.

## Requirements
- Java SE 21+
- `json.jar` (in `lib/`)
- OpenSSL (for SSL keystore/truststore)
- Ollama (for AI rooms, at `http://localhost:11434`)

## Project Structure
- `src/`: Source files (`*.java`)
- `lib/`: `json.jar`
- `bin/`: Compiled classes
- `tokens/`: User session tokens
- `src/users.txt`: User database (`username,hashed_password`)
- `src/server.keystore`: Server SSL keystore
- `src/client.truststore`: Client SSL truststore

## Setup

1. **Ollama**:
   Start Ollama on `http://localhost:11434` with `llama3` model.

## Compilation
From `assign2/`:
```bash
./compile.sh
```
Or:
```bash
javac -cp "lib/json.jar" -d bin src/*.java
```

## Run Server
From `assign2/`:
```bash
./run_server.sh
```
Or:
```bash
java -cp "bin:lib/json.jar" ChatServer 12345
```

## Run Client
From `assign2/`:
```bash
./run_client.sh
```
Or:
```bash
java -Djavax.net.ssl.trustStore=src/client.truststore -Djavax.net.ssl.trustStorePassword=changeit -cp "bin:lib/json.jar" ChatClient
```

## Client Commands
1. **Authentication**:
   - `register`: Create account (prompts for username/password).
   - `login`: Log in (prompts for username/password). Saves token in `tokens/`.

2. **Room Commands**:
   - `LIST_ROOMS`: List available rooms.
   - `CREATE_ROOM <name>`: Create a standard room.
   - `CREATE_AI_ROOM <name> [prompt]`: Create an AI room with optional prompt.
   - `JOIN_ROOM <name>`: Join a room.
   - `LEAVE_ROOM`: Exit current room.
   - `SEND_MESSAGE <text>`: Send message to current room.

## Example Usage
1. Start server:
   ```bash
   ./run_server.sh
   ```
2. Start client 1:
   ```bash
   ./run_client.sh
   ```
   - Enter: `login`, `pombo`, `password123`
   - Send: `CREATE_ROOM testroom`, `JOIN_ROOM testroom`, `SEND_MESSAGE Hello`
   - Output: `JOINED testroom`, `[pombo entrou na sala]`, `pombo: Hello`
3. Start client 2:
   ```bash
   ./run_client.sh
   ```
   - Enter: `login`, `gueno`, `securepass`
   - Send: `LIST_ROOMS`, `JOIN_ROOM testroom`, `SEND_MESSAGE Hi pombo`
   - Output: `ROOMS testroom`, `JOINED testroom`, `[gueno entrou na sala]`, `gueno: Hi pombo`
4. Client 1: Send `LEAVE_ROOM`
   - Output: `LEFT_ROOM`, client 2 sees `[pombo saiu da sala]`

## Testing Fault Tolerance
1. Start server and client 1 (`pombo`):
   ```bash
   ./run_server.sh
   ./run_client.sh
   ```
   - Log in: `pombo`, `password123`
   - Send: `CREATE_ROOM testroom`, `JOIN_ROOM testroom`, `SEND_MESSAGE Olá`
2. Start client 2 (`gueno`):
   ```bash
   ./run_client.sh
   ```
   - Log in: `gueno`, `securepass`
   - Send: `JOIN_ROOM testroom`, `SEND_MESSAGE Hi pombo`
3. Disconnect client 1: Press `Ctrl+C`.
4. Restart client 1:
   ```bash
   ./run_client.sh
   ```
   - Enter: `pombo` (token auto-loaded)
   - Send: `SEND_MESSAGE Olá de novo`
   - Expected: Resumes session, both see `[pombo voltou à sala]`, `pombo: Olá de novo`
5. Test invalid token:
   - Delete `tokens/pombo.txt`
   - Restart client 1, log in again: Forces new authentication.

## Notes
- Tokens expire after 30 minutes (we might change that in the future to support longer times).
- AI rooms require Ollama running on Docker. 