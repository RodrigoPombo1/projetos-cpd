import java.io.*;
import java.net.*;

/**
 * Multithreaded TCP Server that collects sensor readings and provides statistics.
 * Each client connection is handled in a separate thread.
 * Usage: java MultithreadedServer <port> <no_sensors> [<delay_ms>]
 */
public class MultithreadedServer {
    private ServerSocket serverSocket;
    private Sensor[] sensors;
    private boolean running;
    private int ioDelayMs; 
    
    public MultithreadedServer(int port, int numSensors, int ioDelayMs) throws IOException {
        this.serverSocket = new ServerSocket(port);
        this.sensors = new Sensor[numSensors];
        this.ioDelayMs = ioDelayMs;
        
        for (int i = 0; i < numSensors; i++) {
            sensors[i] = new Sensor(i);
        }
        
        this.running = true;
    }
    
    public void start() {
        System.out.println("Server is running on port " + serverSocket.getLocalPort());
        System.out.println("Managing " + sensors.length + " sensors");
        System.out.println("Simulated I/O delay: " + ioDelayMs + "ms");
        
        while (running) {
            try {
                Socket clientSocket = serverSocket.accept();
                System.out.println("Client connected: " + clientSocket.getInetAddress());
                
                ClientHandler handler = new ClientHandler(clientSocket, sensors, ioDelayMs);
                new Thread(handler).start();
                
            } catch (IOException e) {
                if (running) {
                    System.out.println("Error accepting client connection: " + e.getMessage());
                }
            }
        }
    }
    
    public void stop() {
        this.running = false;
        if (serverSocket != null && !serverSocket.isClosed()) {
            try {
                serverSocket.close();
            } catch (IOException e) {
                System.out.println("Error closing server socket: " + e.getMessage());
            }
        }
    }
    
    public static void main(String[] args) {
        if (args.length < 2) {
            System.out.println("Usage: java MultithreadedServer <port> <no_sensors> [<delay_ms>]");
            return;
        }
        
        try {
            int port = Integer.parseInt(args[0]);
            int numSensors = Integer.parseInt(args[1]);
            
            int ioDelay = (args.length > 2) ? Integer.parseInt(args[2]) : 500;
            
            if (numSensors <= 0) {
                System.out.println("Number of sensors must be positive");
                return;
            }
            
            MultithreadedServer server = new MultithreadedServer(port, numSensors, ioDelay);
            
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("Shutting down server...");
                server.stop();
            }));
            
            server.start();
            
        } catch (NumberFormatException e) {
            System.out.println("Invalid port, number of sensors, or delay: " + e.getMessage());
        } catch (IOException e) {
            System.out.println("Socket error: " + e.getMessage());
        }
    }
}

/**
 * Handles a single client connection in a separate thread.
 */
class ClientHandler implements Runnable {
    private Socket clientSocket;
    private Sensor[] sensors;
    private int ioDelayMs;
    
    public ClientHandler(Socket clientSocket, Sensor[] sensors, int ioDelayMs) {
        this.clientSocket = clientSocket;
        this.sensors = sensors;
        this.ioDelayMs = ioDelayMs;
    }
    
    @Override
    public void run() {
        try (
            BufferedReader in = new BufferedReader(new InputStreamReader(clientSocket.getInputStream()));
            PrintWriter out = new PrintWriter(clientSocket.getOutputStream(), true)
        ) {
            String message = in.readLine();
            
            if (message != null) {
                processMessage(message, out);
            }
            
        } catch (IOException e) {
            System.out.println("Error handling client: " + e.getMessage());
        } finally {
            try {
                clientSocket.close();
            } catch (IOException e) {
            }
        }
    }
    
    private void processMessage(String message, PrintWriter out) {
        System.out.println("Thread " + Thread.currentThread().getId() + " - Received: " + message + 
                          " from " + clientSocket.getInetAddress() + ":" + clientSocket.getPort());
        
        simulateIODelay();
        
        String[] parts = message.split(" ");
        
        if (parts.length < 2) {
            System.out.println("Invalid message format");
            return;
        }
        
        String operation = parts[0].toLowerCase();
        int sensorId;
        
        try {
            sensorId = Integer.parseInt(parts[1]);
        } catch (NumberFormatException e) {
            System.out.println("Invalid sensor ID: " + parts[1]);
            sendResponse("ERROR Invalid sensor ID", out);
            return;
        }
        
        if (sensorId < 0 || sensorId >= sensors.length) {
            System.out.println("Sensor ID out of range: " + sensorId);
            sendResponse("ERROR Invalid sensor ID", out);
            return;
        }
        
        switch (operation) {
            case "put":
                if (parts.length < 3) {
                    System.out.println("Put operation missing value");
                    return;
                }
                
                try {
                    float value = Float.parseFloat(parts[2]);
                    sensors[sensorId].addReading(value);
                    System.out.println("Thread " + Thread.currentThread().getId() + 
                                      " - Added reading " + value + " to sensor " + sensorId);
                } catch (NumberFormatException e) {
                    System.out.println("Invalid value format: " + parts[2]);
                }
                break;
                
            case "get":
                float average = sensors[sensorId].getAverage();
                String response = "RESULT " + sensorId + " " + average;
                sendResponse(response, out);
                break;
                
            default:
                System.out.println("Unknown operation: " + operation);
                sendResponse("ERROR Unknown operation", out);
                break;
        }
    }
    
    private void sendResponse(String response, PrintWriter out) {
        out.println(response);
        System.out.println("Thread " + Thread.currentThread().getId() + " - Sent: " + response);
    }
    
    private void simulateIODelay() {
        try {
            System.out.println("Thread " + Thread.currentThread().getId() + 
                              " - Simulating I/O delay of " + ioDelayMs + "ms");
            Thread.sleep(ioDelayMs);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}