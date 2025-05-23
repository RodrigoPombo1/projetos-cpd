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
        if (parts.length >= 1) {
            switch (parts[0].toUpperCase()) {
                case "RECONNECT":
                    if (parts.length == 2) {
                        String token = parts[1];
                        Session existingSession = server.getSession(token);
                        if (existingSession != null) {
                            this.session = existingSession;
                            out.println("RECONNECT_SUCCESS");
                            System.out.println("Reconnect successful for " + session.getUsername() + ", token: " + token); // Log
                            if (session.getCurrentRoom() != null) {
                                Room room = server.getRoom(session.getCurrentRoom());
                                if (room != null) {
                                    System.out.println("Re-adding " + session.getUsername() + " to room: " + session.getCurrentRoom()); // Log
                                    room.addListener(this);
                                    room.broadcast("[" + session.getUsername() + " voltou à sala]");
                                }
                            }
                        } else {
                            out.println("ERROR Invalid token");
                            System.out.println("Invalid token: " + token); // Log
                            System.out.println("Waiting for next command...");
                        }
                    }
                    break;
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
                            boolean isAi = (roomName.length() >= 2) && roomName.regionMatches(true, 0, "AI", 0, 2);
                            if (isAi) {
                                AiRoom aiRoom = new AiRoom(roomName, server.getOllamaClient());
                                server.addRoom(roomName, aiRoom);
                                out.println("CREATING AI ROOM: " + roomName);
                            } else {
                                server.addRoom(roomName, new Room(roomName));
                            }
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
                                    out.println("Message sent to AI room: " + parts[1]); // TODO remove DEBUG print
                                } else {
                                    String message = session.getUsername() + ": " + parts[1];
                                    room.broadcast(message);
                                }
                            }
                            else {
                                out.println("ERROR Message was sent from  a room that does not exist");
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