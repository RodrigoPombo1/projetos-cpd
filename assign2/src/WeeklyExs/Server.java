import java.io.*;
import java.net.*;

/**
 * UDP Server that collects sensor readings and provides statistics.
 * Usage: java Server <port> <no_sensors>
 */
public class Server {
    private DatagramSocket socket;
    private Sensor[] sensors;
    private boolean running;
    
    public Server(int port, int numSensors) throws SocketException {
        this.socket = new DatagramSocket(port);
        this.sensors = new Sensor[numSensors];
        
        for (int i = 0; i < numSensors; i++) {
            sensors[i] = new Sensor(i);
        }
        
        this.running = true;
    }
    
    public void start() {
        System.out.println("Server is running on port " + socket.getLocalPort());
        System.out.println("Managing " + sensors.length + " sensors");
        
        byte[] buffer = new byte[256]; 
        
        while (running) {
            try {
                DatagramPacket packet = new DatagramPacket(buffer, buffer.length);
                socket.receive(packet); 
                
                String message = new String(packet.getData(), 0, packet.getLength());
                
                processMessage(message, packet.getAddress(), packet.getPort());
                
            } catch (IOException e) {
                System.out.println("Error receiving packet: " + e.getMessage());
            }
        }
    }
    
    private void processMessage(String message, InetAddress clientAddress, int clientPort) {
        System.out.println("Received: " + message + " from " + clientAddress + ":" + clientPort);
        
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
            return;
        }
        
        if (sensorId < 0 || sensorId >= sensors.length) {
            System.out.println("Sensor ID out of range: " + sensorId);
            sendResponse("ERROR Invalid sensor ID", clientAddress, clientPort);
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
                sendResponse(response, clientAddress, clientPort);
                break;
                
            default:
                System.out.println("Unknown operation: " + operation);
                sendResponse("ERROR Unknown operation", clientAddress, clientPort);
                break;
        }
    }
    
    private void sendResponse(String response, InetAddress address, int port) {
        try {
            byte[] buffer = response.getBytes();
            DatagramPacket responsePacket = new DatagramPacket(buffer, buffer.length, address, port);
            socket.send(responsePacket);
            System.out.println("Sent: " + response + " to " + address + ":" + port);
        } catch (IOException e) {
            System.out.println("Error sending response: " + e.getMessage());
        }
    }
    
    public static void main(String[] args) {
        if (args.length < 2) {
            System.out.println("Usage: java Server <port> <no_sensors>");
            return;
        }
        
        try {
            int port = Integer.parseInt(args[0]);
            int numSensors = Integer.parseInt(args[1]);
            
            if (numSensors <= 0) {
                System.out.println("Number of sensors must be positive");
                return;
            }
            
            Server server = new Server(port, numSensors);
            server.start();
            
        } catch (NumberFormatException e) {
            System.out.println("Invalid port or number of sensors: " + e.getMessage());
        } catch (SocketException e) {
            System.out.println("Socket error: " + e.getMessage());
        }
    }
}