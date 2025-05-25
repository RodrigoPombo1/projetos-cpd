import java.io.*;
import java.net.*;
import javax.net.ssl.*;

import java.security.SecureRandom;
import java.security.cert.X509Certificate;

public class ChatClient {
    private static String token = null;
    private static String lastUsername = null; 
    private static final int MAX_RECONNECT_ATTEMPTS = 3;
    private static final int RECONNECT_DELAY_MS = 2000;
    private static final String TOKEN_DIR = "tokens";

    public static void main(String[] args) {
        String hostname = "localhost";
        int port = 12345;

        File tokenDir = new File(TOKEN_DIR);
        if (!tokenDir.exists()) {
            tokenDir.mkdirs();
        }

        try (BufferedReader stdIn = new BufferedReader(new InputStreamReader(System.in))) {
            while (true) {
                try {
                    // //  trust manager that trusts all certificates
                    // TrustManager[] trustAllCerts = new TrustManager[] {
                    //     new X509TrustManager() {
                    //         public X509Certificate[] getAcceptedIssuers() { return null; }
                    //         public void checkClientTrusted(X509Certificate[] certs, String authType) { }
                    //         public void checkServerTrusted(X509Certificate[] certs, String authType) { }
                    //     }
                    // };

                    // // Initialize SSL context
                    // SSLContext sslContext = SSLContext.getInstance("TLS");
                    // sslContext.init(null, trustAllCerts, new SecureRandom());
                    // SSLSocketFactory factory = sslContext.getSocketFactory();

                    SSLSocketFactory factory = (SSLSocketFactory) SSLSocketFactory.getDefault();

                    try (SSLSocket socket = (SSLSocket) factory.createSocket(hostname, port);
                         PrintWriter out = new PrintWriter(socket.getOutputStream(), true);
                         BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()))) {

                        // Only try reconnection if we have both token and username from previous session in THIS client instance
                        if (token != null && lastUsername != null) {
                            int attempts = 0;
                            boolean reconnected = false;
                            while (attempts < MAX_RECONNECT_ATTEMPTS && !reconnected) {
                                attempts++;
                                System.out.println("Reconnection attempt " + attempts + " of " + MAX_RECONNECT_ATTEMPTS + "...");
                                out.println("RECONNECT " + token);
                                String response = in.readLine();
                                if (response != null) {
                                    if (response.equals("RECONNECT_SUCCESS")) {
                                        reconnected = true;
                                        System.out.println("Reconnection successful!");
                                    } else if (response.startsWith("ERROR")) {
                                        System.out.println("Server error: " + response);
                                        if (response.contains("Token expired") || response.contains("Invalid token")) {
                                            System.out.println("Invalid or expired token. Please authenticate again.");
                                            clearToken(lastUsername); // Clear expired token
                                            token = null;
                                            lastUsername = null; // Reset username
                                            break; // Exit loop, invalid or expired token
                                        }
                                    } else {
                                        System.out.println("Unexpected response: " + response);
                                    }
                                } else {
                                    System.out.println("Server did not respond.");
                                }
                                if (!reconnected && attempts < MAX_RECONNECT_ATTEMPTS) {
                                    try {
                                        Thread.sleep(RECONNECT_DELAY_MS);
                                    } catch (InterruptedException e) {
                                        Thread.currentThread().interrupt();
                                        System.err.println("Thread interrupted during sleep: " + e.getMessage());
                                    }
                                }
                            }

                            if (reconnected) {
                                handleMessages(stdIn, in, out);
                                continue;
                            } else {
                                System.out.println("All reconnection attempts failed. Please authenticate again.");
                                clearToken(lastUsername); // Clear token after failure
                                token = null;
                                lastUsername = null; // Reset username
                            }
                        }

                        // Initial authentication if token is null OR this is a fresh client instance
                        if (token == null) {
                            System.out.println("Type 'login' to authenticate or 'register' to create account:");
                            String choice = stdIn.readLine();
                            String username = null;
                            if ("register".equalsIgnoreCase(choice)) {
                                System.out.println("Enter username:");
                                username = stdIn.readLine();
                                System.out.println("Enter password:");
                                String password = stdIn.readLine();
                                out.println("REGISTER " + username + " " + password);
                                String response = in.readLine();
                                if (response != null && "REGISTER_SUCCESS".equals(response)) {
                                    System.out.println("Registration successful! Please login now.");
                                    continue;
                                } else {
                                    System.out.println("Registration error: " + (response != null ? response : "Server did not respond"));
                                    continue;
                                }
                            }
                            
                            // Handle login
                            System.out.println("Enter username:");
                            username = stdIn.readLine();
                            lastUsername = username; // Store username
                            
                            // Try to load existing token for this user only if this client instance doesn't have one
                            // This allows resuming sessions but prevents cross-client token sharing
                            String existingToken = loadToken(username);
                            if (existingToken != null) {
                                System.out.println("Found existing token for " + username + ". Attempting to use it...");
                                token = existingToken;
                                continue; 
                            }
                            
                            System.out.println("Enter password:");
                            String password = stdIn.readLine();

                            out.println("AUTH " + username + " " + password);
                            String response = in.readLine();
                            System.out.println("Server response: " + (response != null ? response : "null"));
                            if (response == null) {
                                System.out.println("Error: Server did not respond. Try again.");
                                continue;
                            }
                            if (response.startsWith("AUTH_SUCCESS")) {
                                token = response.split(" ")[1];
                                System.out.println("Authentication successful. Token saved for " + username);
                                saveToken(username, token);
                                out.println("LIST_ROOMS"); 
                                String roomsResponse = in.readLine(); 
                                if (roomsResponse != null && roomsResponse.startsWith("ROOMS")) {
                                    String roomsList = roomsResponse.substring(6); 
                                    System.out.println("Available rooms: " + roomsList);
                                } else {
                                    System.out.println("Error getting room list.");
                                }
                                handleMessages(stdIn, in, out); 
                            } else {
                                System.out.println("Authentication failed. Try again.");
                                continue;
                            }
                        }

                    }
                } catch (IOException e) {
                    System.err.println("I/O error, attempting reconnect in 2 seconds: " + e.getMessage());
                    try {
                        Thread.sleep(2000);
                    } catch (InterruptedException ie) {
                        Thread.currentThread().interrupt();
                    }
                } catch (Exception e) {
                    System.err.println("SSL error: " + e.getMessage());
                }
            }
        } catch (IOException e) {
            System.err.println("Fatal error reading input: " + e.getMessage());
        } catch (Exception e) {
            System.err.println("Unexpected error: " + e.getMessage());
        }
    }

    private static void saveToken(String username, String token) {
        String filePath = TOKEN_DIR + "/" + username + ".txt";
        try (FileWriter fw = new FileWriter(filePath)) {
            fw.write(token);
        } catch (IOException e) {
            System.err.println("Error saving token for " + username + ": " + e.getMessage());
        }
    }

    private static String loadToken(String username) {
        String filePath = TOKEN_DIR + "/" + username + ".txt";
        try (BufferedReader br = new BufferedReader(new FileReader(filePath))) {
            return br.readLine();
        } catch (IOException e) {
            System.out.println("No token found for " + username);
            return null;
        }
    }

    private static void clearToken(String username) {
        if (username == null) return; // Avoid null pointer
        String filePath = TOKEN_DIR + "/" + username + ".txt";
        File tokenFile = new File(filePath);
        if (tokenFile.exists()) {
            try {
                tokenFile.delete();
            } catch (SecurityException e) {
                System.err.println("Error deleting token for " + username + ": " + e.getMessage());
            }
        }
    }

    private static void handleMessages(BufferedReader stdIn, BufferedReader in, PrintWriter out) throws IOException {
        Thread reader = new Thread(() -> {
            try {
                String serverMessage;
                while ((serverMessage = in.readLine()) != null) {
                    System.out.println(serverMessage);
                }
            } catch (IOException e) {
                System.err.println("Connection lost: " + e.getMessage());
            } catch (Exception e) {
                System.err.println("Error reading messages from server: " + e.getMessage());
            }
        });
        reader.start();

        String userInput;
        while ((userInput = stdIn.readLine()) != null) {
            out.println(userInput);
        }
    }
}