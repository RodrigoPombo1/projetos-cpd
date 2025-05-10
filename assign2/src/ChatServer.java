import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;
import java.net.Socket;

public class ChatServer {
    private final int port;
    private final UserDatabase userDatabase;
    private final Map<String, Session> sessions;
    private final java.util.concurrent.locks.Lock sessionsLock;
    private final ExecutorService executor;
    private volatile boolean running; 

    public ChatServer(int port, String userFile) throws IOException {
        this.port = port;
        this.userDatabase = new UserDatabase(userFile);
        this.sessions = new HashMap<>();
        this.sessionsLock = new java.util.concurrent.locks.ReentrantLock();
        this.executor = Executors.newVirtualThreadPerTaskExecutor();
        this.running = true;
    }

    public void start() throws IOException {
        try (ServerSocket serverSocket = new ServerSocket(port)) {
            System.out.println("Server started on port " + port);
            while (running) {
                Socket clientSocket = serverSocket.accept();
                System.out.println("New client connected: " + clientSocket.getInetAddress());
                ClientHandler handler = new ClientHandler(clientSocket, this);
                executor.submit(handler); 
            }
        } catch (IOException e) {
            if (running) {
                System.err.println("Server error: " + e.getMessage());
            }
        } finally {
            executor.shutdown();
        }
    }

    public UserDatabase getUserDatabase() {
        return userDatabase;
    }

    public Session getSession(String token) {
        sessionsLock.lock();
        try {
            return sessions.get(token);
        } finally {
            sessionsLock.unlock();
        }
    }

    public void addSession(String token, Session session) {
        sessionsLock.lock();
        try {
            sessions.put(token, session);
        } finally {
            sessionsLock.unlock();
        }
    }

    public void stop() {
        running = false;
    }

    public static void main(String[] args) {
        if (args.length < 1) {
            System.out.println("Usage: java ChatServer <port>");
            return;
        }
        try {
            int port = Integer.parseInt(args[0]);
            ChatServer server = new ChatServer(port, "users.txt");
            server.start();
        } catch (IOException e) {
            System.err.println("Failed to start server: " + e.getMessage());
        }
    }
}