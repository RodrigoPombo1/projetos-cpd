import java.io.*;
import java.net.*;

/**
 * UDP Client for sending sensor data or requesting sensor statistics.
 * Usage: java Client <addr> <port> <op> <id> [<val>]
 */
public class Client {
    
    private static final int TIMEOUT = 5000; 
    
    public static void main(String[] args) {
        if (args.length < 4) {
            System.out.println("Usage: java Client <addr> <port> <op> <id> [<val>]");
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
        
        try {
            InetAddress address = InetAddress.getByName(serverAddress);
            
            DatagramSocket socket = new DatagramSocket();
            socket.setSoTimeout(TIMEOUT); 
            
            if (operation.equals("get")) {
                performGetOperation(socket, address, port, sensorId);
            } else if (operation.equals("put")) {
                if (args.length < 5) {
                    System.out.println("Put operation requires a value");
                    return;
                }
                
                try {
                    float value = Float.parseFloat(args[4]);
                    performPutOperation(socket, address, port, sensorId, value);
                } catch (NumberFormatException e) {
                    System.out.println("Invalid value: " + args[4]);
                }
            } else {
                System.out.println("Invalid operation: " + operation + " (must be 'get' or 'put')");
            }
            
        } catch (UnknownHostException e) {
            System.out.println("Unknown host: " + serverAddress);
        } catch (SocketException e) {
            System.out.println("Socket error: " + e.getMessage());
        }
    }
    
    private static void performGetOperation(DatagramSocket socket, InetAddress address, 
                                           int port, int sensorId) {
        try {
            String message = "get " + sensorId;
            byte[] buffer = message.getBytes();
            
            DatagramPacket requestPacket = 
                new DatagramPacket(buffer, buffer.length, address, port);
            socket.send(requestPacket);
            System.out.println("Sent: " + message);
            
            byte[] responseBuffer = new byte[256];
            DatagramPacket responsePacket = 
                new DatagramPacket(responseBuffer, responseBuffer.length);
            
            try {
                socket.receive(responsePacket);
                
                String response = new String(responsePacket.getData(), 0, responsePacket.getLength());
                System.out.println("Response: " + response);
                
                String[] parts = response.split(" ");
                if (parts.length >= 3 && parts[0].equals("RESULT")) {
                    int id = Integer.parseInt(parts[1]);
                    float average = Float.parseFloat(parts[2]);
                    System.out.println("Sensor " + id + " average: " + average);
                } else {
                    System.out.println("Invalid response format");
                }
                
            } catch (SocketTimeoutException e) {
                System.out.println("Timeout: No response received from server");
            }
            
        } catch (IOException e) {
            System.out.println("I/O error: " + e.getMessage());
        } finally {
            socket.close();
        }
    }
    
    private static void performPutOperation(DatagramSocket socket, InetAddress address, 
                                           int port, int sensorId, float value) {
        try {
            String message = "put " + sensorId + " " + value;
            byte[] buffer = message.getBytes();
            
            DatagramPacket packet = 
                new DatagramPacket(buffer, buffer.length, address, port);
            socket.send(packet);
            
            System.out.println("Sent reading " + value + " for sensor " + sensorId);
            
            Thread.sleep(1000);
            
        } catch (IOException e) {
            System.out.println("I/O error: " + e.getMessage());
        } catch (InterruptedException e) {
            System.out.println("Sleep interrupted: " + e.getMessage());
        } finally {
            socket.close();
        }
    }
}