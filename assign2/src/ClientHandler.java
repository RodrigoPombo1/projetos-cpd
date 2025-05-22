import java.io.*;
import java.net.*;
import java.util.*;
import java.net.Socket;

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
                processCommand(command);
            }

            while (session != null) {
                String nextCommand = in.readLine();
                if (nextCommand == null) break;
                processCommand(nextCommand);
            }
        } catch (IOException e) {
            System.err.println("Client error: " + e.getMessage());
        } finally {
            try {
                socket.close();
            } catch (IOException e) {
                System.err.println("Error closing socket: " + e.getMessage());
            }
        }
    }

    private void processCommand(String command) {
        String[] parts = command.split(" ", 2);
        if (parts.length >= 1) {
            switch (parts[0].toUpperCase()) {
                case "AUTH":
                    if (parts.length == 2) {
                        String[] authParts = parts[1].split(" ");
                        if (authParts.length == 2) {
                            handleAuthentication(authParts[0], authParts[1]);
                        } else {
                            out.println("ERROR Invalid AUTH format");
                        }
                    }
                    break;
                case "LIST_ROOMS":
                    if (session != null) {
                        List<String> roomNames = server.listRooms();
                        out.println("ROOMS " + String.join(",", roomNames));
                    } else {
                        out.println("ERROR Not authenticated");
                    }
                    break;
                case "JOIN_ROOM":
                    if (session != null && parts.length == 2) {
                        String roomName = parts[1];
                        Room room = server.getRoom(roomName);
                        if (room != null) {
                            room.addListener(this);
                            session.setCurrentRoom(roomName);
                            if (room instanceof AiRoom) {
                                out.println("JOINED_AI " + roomName);
                                if (server.getOllamaClient().isAvailable()) {
                                    out.println("AI has started");
                                } else {
                                    out.println("AI is not reachable");
                                }
                            } else {
                                out.println("JOINED " + roomName);
                            }
                            room.broadcast("[" + session.getUsername() + " entrou na sala]");
                        } else {
                            out.println("ERROR Room does not exist");
                        }
                    } else {
                        out.println("ERROR Invalid JOIN_ROOM command");
                    }
                    break;
                case "CREATE_ROOM":
                    if (session != null && parts.length == 2) {
                        String roomName = parts[1];
                        if (server.getRoom(roomName) == null) {
                            // Deteta prefixo "AI" (case-insensitive nas 2 primeiras letras)
                            boolean isAi = roomName.length() >= 2 && roomName.regionMatches(true, 0, "AI", 0, 2);
                            if (isAi) {
                                AiRoom aiRoom = new AiRoom(roomName, server.getOllamaClient());
                                server.addRoom(roomName, aiRoom);
                            } else {
                                server.addRoom(roomName, new Room(roomName));
                            }
                            // newRoom.addListener(this);
                            session.setCurrentRoom(roomName);
                            out.println("CREATED " + roomName);
                        } else {
                            out.println("ERROR Room already exists");
                        }
                    } else {
                        out.println("ERROR Invalid CREATE_ROOM command");
                    }
                    break;
                case "SEND_MESSAGE":
                    if (session != null && parts.length == 2) {
                        String currentRoomName = session.getCurrentRoom();
                        if (currentRoomName != null) {
                            Room room = server.getRoom(currentRoomName);
                            if (room != null) {
                                if (room instanceof AiRoom aiRoom) {
                                    aiRoom.onUserMessage(session.getUsername(), parts[1]);
                                } else {
                                    String message = session.getUsername() + ": " + parts[1];
                                    room.broadcast(message);
                                }
                            }
                        } else {
                            out.println("ERROR Not in a room");
                        }
                    } else {
                        out.println("ERROR Invalid SEND_MESSAGE command");
                    }
                    break;
                default:
                    out.println("ERROR Unknown command");
            }
        }
    }

    private void handleAuthentication(String username, String password) {
        if (server.getUserDatabase().authenticate(username, password)) {
            String token = UUID.randomUUID().toString();
            session = new Session(username);
            server.addSession(token, session);
            out.println("AUTH_SUCCESS " + token);
        } else {
            out.println("AUTH_FAILURE");
        }
    }

    public String getUsername() {
        return session != null ? session.getUsername() : null;
    }

    public void sendMessage(String message) {
        out.println(message);
    }
}