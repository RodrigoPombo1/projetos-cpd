import java.io.*;
import java.net.*;

public class ChatClient {
    private static String token = null;

    public static void main(String[] args) {
        String hostname = "localhost";
        int port = 12345;

        try (BufferedReader stdIn = new BufferedReader(new InputStreamReader(System.in))) {
            while (true) {
                // Tenta conectar/reconectar
                try (Socket socket = new Socket(hostname, port);
                     PrintWriter out = new PrintWriter(socket.getOutputStream(), true);
                     BufferedReader in = new BufferedReader(new InputStreamReader(socket.getInputStream()))) {

                    if (token != null) {
                        // Tenta reconectar com o token
                        out.println("RECONNECT " + token);
                        String response = in.readLine();
                        System.out.println("Server response: " + (response != null ? response : "null"));
                        if (response == null || !response.equals("RECONNECT_SUCCESS")) {
                            System.out.println("Reconexão falhou, token inválido.");
                            token = null; 
                        } else {
                            // Reconexão bem-sucedida
                            handleMessages(stdIn, in, out);
                            continue;
                        }
                    }

                    // Autenticação inicial se token for null
                    if (token == null) {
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
                            handleMessages(stdIn, in, out);
                        } else {
                            System.out.println("Autenticação falhou. Tente novamente.");
                            continue;
                        }
                    }

                } catch (IOException e) {
                    System.err.println("Erro de I/O, tentando reconectar em 2 segundos: " + e.getMessage());
                    try {
                        Thread.sleep(2000);
                    } catch (InterruptedException ie) {
                        Thread.currentThread().interrupt();
                    }
                }
            }
        } catch (IOException e) {
            System.err.println("Erro fatal ao ler input: " + e.getMessage());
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
            }
        });
        reader.start();

        String userInput;
        while ((userInput = stdIn.readLine()) != null) {
            out.println(userInput);
        }
    }
}