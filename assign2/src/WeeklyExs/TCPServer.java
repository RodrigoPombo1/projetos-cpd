import java.io.*;
import java.net.*;

/**
 * TCP Server that collects sensor readings and provides statistics.
 * Usage: java TCPServer <port> <no_sensors>
 */
public class TCPServer {
    private ServerSocket serverSocket;
    private Sensor[] sensors;
    private boolean running;
    
    public TCPServer(int port, int numSensors) throws IOException {
        this.serverSocket = new ServerSocket(port);
        this.sensors = new Sensor[numSensors];
        
        for (int i = 0; i < numSensors; i++) {
            sensors[i] = new Sensor(i);
        }
        
        this.running = true;
    }
    
    public void start() {
        System.out.println("Server is running on port " + serverSocket.getLocalPort());
        System.out.println("Managing " + sensors.length + " sensors");
        
        while (running) {
            try {
                Socket clientSocket = serverSocket.accept();
                System.out.println("Client connected: " + clientSocket.getInetAddress());
                
                // Handle each client connection
                handleClient(clientSocket);
                
            } catch (IOException e) {
                System.out.println("Error accepting client connection: " + e.getMessage());
            }
        }
    }
    
    private void handleClient(Socket clientSocket) {
        try (
            BufferedReader in = new BufferedReader(new InputStreamReader(clientSocket.getInputStream()));
            PrintWriter out = new PrintWriter(clientSocket.getOutputStream(), true)
        ) {
            String message = in.readLine();
            
            if (message != null) {
                processMessage(message, clientSocket, out);
            }
            
        } catch (IOException e) {
            System.out.println("Error handling client: " + e.getMessage());
        } finally {
            try {
                clientSocket.close();
            } catch (IOException e) {
                // Ignore close errors
            }
        }
    }
    
    private void processMessage(String message, Socket clientSocket, PrintWriter out) {
        System.out.println("Received: " + message + " from " + 
                           clientSocket.getInetAddress() + ":" + clientSocket.getPort());
        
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
                    System.out.println("Added reading " + value + " to sensor " + sensorId);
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
        System.out.println("Sent: " + response);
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
            System.out.println("Usage: java TCPServer <port> <no_sensors>");
            return;
        }
        
        try {
            int port = Integer.parseInt(args[0]);
            int numSensors = Integer.parseInt(args[1]);
            
            if (numSensors <= 0) {
                System.out.println("Number of sensors must be positive");
                return;
            }
            
            TCPServer server = new TCPServer(port, numSensors);
            server.start();
            
        } catch (NumberFormatException e) {
            System.out.println("Invalid port or number of sensors: " + e.getMessage());
        } catch (IOException e) {
            System.out.println("Socket error: " + e.getMessage());
        }
    }
}