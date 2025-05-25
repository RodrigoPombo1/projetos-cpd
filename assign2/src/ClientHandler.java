import java.io.*;
import java.net.*;
import java.util.*;

public class ClientHandler implements Runnable {
    private final Socket socket;
    private final ChatServer server;
    private Session session;
    private BufferedReader in;
    private PrintWriter out;

    public ClientHandler(Socket socket, ChatServer server) {
        this.socket = socket;
        this.server = server;
    }

    @Override
    public void run() {
        try {
            in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
            out = new PrintWriter(socket.getOutputStream(), true);

            String command = in.readLine();
            if (command != null) {
                System.out.println("Received command: " + command); // Log
                processCommand(command);
            }

            while (session != null) {
                String nextCommand = in.readLine();
                if (nextCommand == null) {
                    System.out.println("Client disconnected abruptly"); // Log
                    break; // Cliente desconectou
                }
                System.out.println("Received command: " + nextCommand); // Log
                processCommand(nextCommand);
            }
        } catch (IOException e) {
            System.err.println("Client error: " + e.getMessage());
        } finally {
            System.out.println("Cleaning up client, session: " + (session != null ? session.getUsername() : "null")); // Log
            if (session != null && session.getCurrentRoom() != null) {
                Room room = server.getRoom(session.getCurrentRoom());
                if (room != null) {
                    System.out.println("Removing " + session.getUsername() + " from room: " + session.getCurrentRoom()); // Log
                    room.removeListener(this);
                    room.broadcast("[" + session.getUsername() + " saiu da sala]");
                }
            }
            try {
                socket.close();
            } catch (IOException e) {
                System.err.println("Error closing socket: " + e.getMessage());
            }
        }
    }

    private void processCommand(String command) {
        String[] parts = command.split(" ", 2);
        if (parts.length < 1) {
            out.println("ERROR Invalid command format");
            return;
        }
        switch (parts[0].toUpperCase()) {
            case "RECONNECT": {
                if (parts.length != 2) {
                    break;
                }
                String token = parts[1];
                Session existingSession = server.getSession(token);
                if (existingSession == null) {
                    out.println("ERROR Invalid token");
                    System.out.println("Invalid token: " + token);
                    break;
                }
                long currentTime = System.currentTimeMillis();
                if (currentTime - existingSession.getCreatedAt() > ChatServer.TOKEN_EXPIRATION_MS) {
                    out.println("ERROR Token expired");
                    break;
                }
                this.session = existingSession;
                out.println("RECONNECT_SUCCESS");
                System.out.println("Reconnect successful for " + session.getUsername() + ", token: " + token);
                if (session.getCurrentRoom() == null) {
                    out.println("NOT_IN_ROOM");
                    break;
                }
                Room room = server.getRoom(session.getCurrentRoom());
                if (room == null) {
                    out.println("ERROR Room does not exist");
                    break;
                }
                System.out.println("Re-adding " + session.getUsername() + " to room: " + session.getCurrentRoom());
                room.addListener(this);
                room.broadcast("[" + session.getUsername() + " voltou à sala]");
                break;
            }
            case "REGISTER": {
                if (parts.length != 2) {
                    out.println("ERROR Invalid REGISTER format");
                    break;
                }
                String[] regParts = parts[1].split(" ");
                if (regParts.length != 2) {
                    out.println("ERROR Invalid REGISTER format");
                    break;
                }
                try {
                    server.getUserDatabase().registerUser(regParts[0], regParts[1]);
                    out.println("REGISTER_SUCCESS");
                    System.out.println("User registered: " + regParts[0]); // Log
                } catch (IllegalArgumentException e) {
                    out.println("REGISTER_FAILURE " + e.getMessage());
                    System.out.println("Registration failed: " + e.getMessage()); // Log
                } catch (Exception e) {
                    out.println("REGISTER_FAILURE Unknown error");
                    System.out.println("Registration error: " + e.getMessage()); // Log
                }
                break;
            }
            case "AUTH": {
                if (parts.length != 2) {
                    out.println("ERROR Invalid AUTH format");
                    break;
                }
                String[] authParts = parts[1].split(" ");
                if (authParts.length != 2) {
                    out.println("ERROR Invalid AUTH format");
                    break;
                }
                handleAuthentication(authParts[0], authParts[1]);
                break;
            }
            case "LIST_ROOMS": {
                if (session == null) {
                    out.println("ERROR Not authenticated: session == null");
                    break;
                }
                List<String> roomNames = server.listRooms();
                out.println("ROOMS " + String.join(",", roomNames));
                break;
            }
            case "JOIN_ROOM": {
                if (session == null || parts.length != 2) {
                    out.println("ERROR Invalid JOIN_ROOM command");
                    break;
                }
                String roomName = parts[1];
                Room room = server.getRoom(roomName);
                if (room == null) {
                    out.println("ERROR Room does not exist");
                    break;
                }
                room.addListener(this);
                session.setCurrentRoom(roomName);
                if (!(room instanceof AiRoom)) {
                    out.println("JOINED " + roomName);
                    room.broadcast("[" + session.getUsername() + " entrou na sala]");
                    break;
                }
                out.println("JOINED_AI " + roomName);
                if (!server.getOllamaClient().isAvailable()) {
                    out.println("AI is not reachable");
                    break;
                }
                out.println("AI has started");
                break;
            }
            case "CREATE_ROOM": {
                if (session == null || parts.length != 2) {
                    out.println("ERROR Invalid CREATE_ROOM command");
                    break;
                }
                String roomName = parts[1];
                if (server.getRoom(roomName) != null) {
                    out.println("ERROR Room already exists");
                    break;
                }
                server.addRoom(roomName, new Room(roomName));
                session.setCurrentRoom(roomName);
                out.println("CREATED " + roomName);
                break;
            }
            case "CREATE_AI_ROOM": {
                if (session == null || parts.length != 2) {
                    out.println("ERROR Invalid CREATE_AI_ROOM command");
                    break;
                }
                String[] aiParts = parts[1].split(" ", 2);
                String roomName = aiParts[0];
                String prompt = aiParts.length == 2 ? aiParts[1] : null;
                if (server.getRoom(roomName) != null) {
                    out.println("ERROR Room already exists");
                    break;
                }
                AiRoom aiRoom = prompt != null ? new AiRoom(roomName, server.getOllamaClient(), prompt) : new AiRoom(roomName, server.getOllamaClient());
                server.addRoom(roomName, aiRoom);
                session.setCurrentRoom(roomName);
                out.println("CREATED_AI " + roomName);
                break;
            }
            case "SEND_MESSAGE": {
                if (session == null || parts.length != 2) {
                    out.println("ERROR Invalid SEND_MESSAGE command");
                    break;
                }
                String currentRoomName = session.getCurrentRoom();
                if (currentRoomName == null) {
                    out.println("ERROR Not in a room");
                    break;
                }
                Room room = server.getRoom(currentRoomName);
                if (room == null) {
                    out.println("ERROR Message was sent from a room that does not exist");
                    break;
                }
                if (room instanceof AiRoom aiRoom) {
                    aiRoom.onUserMessage(session.getUsername(), parts[1]);
                    out.println("Message sent to AI room: " + parts[1]); // TODO remove DEBUG print
                } else {
                    String message = session.getUsername() + ": " + parts[1];
                    room.broadcast(message);
                }
                break;
            }
            case "LEAVE_ROOM": {
                if (session == null) {
                    out.println("ERROR Not authenticated");
                    break;
                }
                String currentRoomName = session.getCurrentRoom();
                if (currentRoomName == null) {
                    out.println("ERROR Not in a room");
                    break;
                }
                Room room = server.getRoom(currentRoomName);
                if (room != null) {
                    room.removeListener(this);
                    room.broadcast("[" + session.getUsername() + " saiu da sala]");
                }
                session.setCurrentRoom(null);
                out.println("LEFT_ROOM");
                break;
            }
            default: {
                out.println("ERROR Unknown command");
                break;
            }
        }
    }

    private void handleAuthentication(String username, String password) {
        if (!server.getUserDatabase().authenticate(username, password)) {
            out.println("AUTH_FAILURE");
        }
        String token = UUID.randomUUID().toString();
        session = new Session(username);
        server.addSession(token, session);
        out.println("AUTH_SUCCESS " + token);
    }

    public String getUsername() {
        return session != null ? session.getUsername() : null;
    }

    public void sendMessage(String message) {
        out.println(message);
    }
}