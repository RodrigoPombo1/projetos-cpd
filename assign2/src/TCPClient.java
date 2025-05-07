import java.io.*;
import java.net.*;

/**
 * TCP Client for sending sensor data or requesting sensor statistics.
 * Uses exponential backoff to handle server unavailability.
 * Usage: java TCPClient <addr> <port> <op> <id> [<val>]
 */
public class TCPClient {
    
    private static final int INITIAL_TIMEOUT = 1000; // 1 second
    private static final int MAX_TIMEOUT = 30000;    // 30 seconds
    private static final int MAX_ATTEMPTS = 5;       // Maximum connection attempts
    
    public static void main(String[] args) {
        if (args.length < 4) {
            System.out.println("Usage: java TCPClient <addr> <port> <op> <id> [<val>]");
            return;
        }
        
        String serverAddress = args[0];
        int port;
        
        try {
            port = Integer.parseInt(args[1]);
        } catch (NumberFormatException e) {
            System.out.println("Invalid port number: " + args[1]);
            return;
        }
        
        String operation = args[2].toLowerCase();
        int sensorId;
        
        try {
            sensorId = Integer.parseInt(args[3]);
        } catch (NumberFormatException e) {
            System.out.println("Invalid sensor ID: " + args[3]);
            return;
        }
        
        if (operation.equals("get")) {
            performGetOperation(serverAddress, port, sensorId);
        } else if (operation.equals("put")) {
            if (args.length < 5) {
                System.out.println("Put operation requires a value");
                return;
            }
            
            try {
                float value = Float.parseFloat(args[4]);
                performPutOperation(serverAddress, port, sensorId, value);
            } catch (NumberFormatException e) {
                System.out.println("Invalid value: " + args[4]);
            }
        } else {
            System.out.println("Invalid operation: " + operation + " (must be 'get' or 'put')");
        }
    }
    
    private static Socket connectWithExponentialBackoff(String serverAddress, int port) {
        int timeout = INITIAL_TIMEOUT;
        int attempts = 0;
        
        while (attempts < MAX_ATTEMPTS) {
            try {
                return new Socket(serverAddress, port);
            } catch (IOException e) {
                attempts++;
                
                if (attempts >= MAX_ATTEMPTS) {
                    System.out.println("Failed to connect after " + MAX_ATTEMPTS + " attempts.");
                    break;
                }
                
                System.out.println("Connection attempt " + attempts + " failed. Retrying in " + 
                                  (timeout / 1000) + " seconds...");
                
                try {
                    Thread.sleep(timeout);
                } catch (InterruptedException ie) {
                    Thread.currentThread().interrupt();
                }
                
                timeout = Math.min(timeout * 2, MAX_TIMEOUT);
            }
        }
        
        return null;
    }
    
    private static void performGetOperation(String serverAddress, int port, int sensorId) {
        Socket socket = connectWithExponentialBackoff(serverAddress, port);
        
        if (socket == null) {
            return;
        }
        
        try (
            PrintWriter out = new PrintWriter(socket.getOutputStream(), true);
            BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()))
        ) {
            // Send request to server
            String message = "get " + sensorId;
            out.println(message);
            System.out.println("Sent: " + message);
            
            // Receive response
            String response = in.readLine();
            if (response != null) {
                System.out.println("Response: " + response);
                
                String[] parts = response.split(" ");
                if (parts.length >= 3 && parts[0].equals("RESULT")) {
                    int id = Integer.parseInt(parts[1]);
                    float average = Float.parseFloat(parts[2]);
                    System.out.println("Sensor " + id + " average: " + average);
                } else {
                    System.out.println("Invalid response format");
                }
            } else {
                System.out.println("No response received from server");
            }
            
        } catch (IOException e) {
            System.out.println("I/O error: " + e.getMessage());
        } finally {
            try {
                socket.close();
            } catch (IOException e) {
                // Ignore close errors
            }
        }
    }
    
    private static void performPutOperation(String serverAddress, int port, int sensorId, float value) {
        Socket socket = connectWithExponentialBackoff(serverAddress, port);
        
        if (socket == null) {
            return;
        }
        
        try (PrintWriter out = new PrintWriter(socket.getOutputStream(), true)) {
            // Send data to server
            String message = "put " + sensorId + " " + value;
            out.println(message);
            
            System.out.println("Sent reading " + value + " for sensor " + sensorId);
            
            Thread.sleep(1000); 
            
        } catch (IOException e) {
            System.out.println("I/O error: " + e.getMessage());
        } catch (InterruptedException e) {
            System.out.println("Sleep interrupted: " + e.getMessage());
        } finally {
            try {
                socket.close();
            } catch (IOException e) {
                // Ignore close errors
            }
        }
    }
}