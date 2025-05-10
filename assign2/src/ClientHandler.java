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
        String[] parts = command.split(" ");
        if (parts.length >= 1) {
            switch (parts[0].toUpperCase()) {
                case "AUTH":
                    if (parts.length == 3) {
                        handleAuthentication(parts[1], parts[2]);
                    } else {
                        out.println("ERROR Invalid AUTH format");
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
}