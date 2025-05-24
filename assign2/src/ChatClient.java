import java.io.*;
import java.net.*;
import javax.net.ssl.*;

import java.security.SecureRandom;
import java.security.cert.X509Certificate;

public class ChatClient {
    private static String token = null;
    private static final int MAX_RECONNECT_ATTEMPTS = 3;
    private static final int RECONNECT_DELAY_MS = 2000;

    public static void main(String[] args) {
        String hostname = "localhost";
        int port = 12345;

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

                        if (token != null) {
                            int attempts = 0;
                            boolean reconnected = false;
                            while (attempts < MAX_RECONNECT_ATTEMPTS && !reconnected) {
                                attempts++;
                                System.out.println("Tentativa de reconexão " + attempts + " de " + MAX_RECONNECT_ATTEMPTS + "...");
                                out.println("RECONNECT " + token);
                                String response = in.readLine();
                                if (response != null) {
                                    if (response.equals("RECONNECT_SUCCESS")) {
                                        reconnected = true;
                                        System.out.println("Reconexão bem-sucedida!");
                                    } else if (response.startsWith("ERROR")) {
                                        System.out.println("Erro do servidor: " + response);
                                        if (response.contains("Token expired")) {
                                            System.out.println("Token expirou. Por favor, autentique-se novamente.");
                                            token = null;
                                            break; // Sai do loop, pq o token expirou
                                        } else if (response.contains("Invalid token")) {
                                            System.out.println("Token inválido. Por favor, autentique-se novamente.");
                                            token = null;
                                            break;
                                        }
                                    } else {
                                        System.out.println("Resposta inesperada: " + response);
                                    }
                                } else {
                                    System.out.println("Servidor não respondeu.");
                                }
                                if (!reconnected && attempts < MAX_RECONNECT_ATTEMPTS) {
                                    try {
                                        Thread.sleep(RECONNECT_DELAY_MS);
                                    } catch (InterruptedException e) {
                                        Thread.currentThread().interrupt();
                                        System.err.println("Thread interrompida durante sleep: " + e.getMessage());
                                    }
                                }
                            }

                            if (reconnected) {
                                // Reconexão bem-sucedida
                                handleMessages(stdIn, in, out);
                                continue;
                            } else {
                                System.out.println("Todas as tentativas de reconexão falharam. Por favor, autentique-se novamente.");
                                token = null;
                            }
                        }

                        // Autenticação inicial se token for null
                        if (token == null) {
                            System.out.println("Digite 'login' para autenticar ou 'registar' para criar conta:");
                            String choice = stdIn.readLine();
                            if ("registar".equalsIgnoreCase(choice)) {
                                System.out.println("Digite o username:");
                                String username = stdIn.readLine();
                                System.out.println("Digite a password:");
                                String password = stdIn.readLine();
                                out.println("REGISTER " + username + " " + password);
                                String response = in.readLine();
                                if (response != null && "REGISTER_SUCCESS".equals(response)) {
                                    System.out.println("Registo bem-sucedido! Faça login agora.");
                                    continue;
                                } else {
                                    System.out.println("Erro no registo: " + (response != null ? response : "Servidor não respondeu"));
                                    continue;
                                }
                            }
                            System.out.println("Digite o username:");
                            String username = stdIn.readLine();
                            System.out.println("Digite a password:");
                            String password = stdIn.readLine();

                            out.println("AUTH " + username + " " + password);
                            String response = in.readLine();
                            System.out.println("Server response: " + (response != null ? response : "null"));
                            if (response == null) {
                                System.out.println("Erro: Servidor não respondeu. Tente novamente.");
                                continue;
                            }
                            if (response.startsWith("AUTH_SUCCESS")) {
                                token = response.split(" ")[1];
                                System.out.println("Autenticação bem-sucedida. A obter lista de salas...");
                                out.println("LIST_ROOMS"); 
                                String roomsResponse = in.readLine(); 
                                if (roomsResponse != null && roomsResponse.startsWith("ROOMS")) {
                                    String roomsList = roomsResponse.substring(6); 
                                    System.out.println("Salas disponíveis: " + roomsList);
                                } else {
                                    System.out.println("Erro ao obter lista de salas.");
                                }
                                handleMessages(stdIn, in, out); 
                            } else {
                                System.out.println("Autenticação falhou. Tente novamente.");
                                continue;
                            }
                        }

                    }
                } catch (IOException e) {
                    System.err.println("Erro de I/O, tentando reconectar em 2 segundos: " + e.getMessage());
                    try {
                        Thread.sleep(2000);
                    } catch (InterruptedException ie) {
                        Thread.currentThread().interrupt();
                    }
                } catch (Exception e) {
                    System.err.println("Erro de SSL: " + e.getMessage());
                }
            }
        } catch (IOException e) {
            System.err.println("Erro fatal ao ler input: " + e.getMessage());
        } catch (Exception e) {
            System.err.println("Erro inesperado: " + e.getMessage());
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
                System.err.println("Conexão perdida: " + e.getMessage());
            } catch (Exception e) {
                System.err.println("Erro ao ler mensagens do servidor: " + e.getMessage());
            }
        });
        reader.start();

        String userInput;
        while ((userInput = stdIn.readLine()) != null) {
            out.println(userInput);
        }
    }
}