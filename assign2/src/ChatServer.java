import java.io.*;
import java.net.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.locks.*;
import javax.net.ssl.*;

public class ChatServer {
    public static final long TOKEN_EXPIRATION_MS = 1_800_000;
    private final int port;
    private final UserDatabase userDatabase;
    private final Map<String, Session> sessions;
    private final java.util.concurrent.locks.Lock sessionsLock;
    private final ExecutorService executor;
    private volatile boolean running; 
    private final Map<String, Room> rooms = new HashMap<>();
    private final Lock roomsLock = new ReentrantLock();
    private final ReadWriteLock rwLock = new ReentrantReadWriteLock();
    private final Lock readLock = rwLock.readLock();
    private final Lock writeLock = rwLock.writeLock();
    private final OllamaClient ollama; 

    public OllamaClient getOllamaClient() {
        return ollama;
    }

    public ChatServer(int port, String userFile) throws IOException {
        this.port = port;
        this.userDatabase = new UserDatabase(userFile);
        this.sessions = new HashMap<>();
        this.sessionsLock = new java.util.concurrent.locks.ReentrantLock();
        this.executor = Executors.newVirtualThreadPerTaskExecutor();
        this.ollama = new OllamaClient("http://localhost:11434"); 
        // this.ollama = null;
        this.running = true;
    }

    public void start() throws IOException {
        System.setProperty("javax.net.ssl.keyStore", "src/server.keystore");
        System.setProperty("javax.net.ssl.keyStorePassword", "juzwy1-Dihcak-ciwnag");
        SSLServerSocketFactory factory = (SSLServerSocketFactory) SSLServerSocketFactory.getDefault();
        try (SSLServerSocket serverSocket = (SSLServerSocket) factory.createServerSocket(port)) {
            System.out.println("Secure server started on port " + port);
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
        } catch (Exception e) {
            System.out.println("Error adding session: " + e.getMessage());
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
            ChatServer server = new ChatServer(port, "src/users.txt");
            server.start();
        } catch (IOException e) {
            System.err.println("Failed to start server: " + e.getMessage());
        }
    }

    public void addRoom(String name, Room room) {
        roomsLock.lock();
        try {
            rooms.put(name, room);
        } catch (Exception e) {
            System.out.println("Error adding room: " + e.getMessage());
        } finally {
            roomsLock.unlock();
        }
    }

    public Room getRoom(String name) {
        roomsLock.lock();
        try {
            return rooms.get(name);
        } finally {
            roomsLock.unlock();
        }
    }

    public List<String> listRooms() {
        roomsLock.lock();
        try {
            return new ArrayList<>(rooms.keySet());
        } finally {
            roomsLock.unlock();
        }
    }
}