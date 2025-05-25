import org.json.JSONArray;
import org.json.JSONObject;

import java.io.FileInputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.security.KeyStore;
import java.util.List;

import javax.net.ssl.SSLContext;
import javax.net.ssl.TrustManagerFactory;

public class OllamaClient {
    private final HttpClient http;
    private final String baseUrl;

    public OllamaClient(String baseUrl) {
        this.baseUrl = baseUrl;
        // try {
        //     this.http = HttpClient.newHttpClient();
        // } catch (Exception e) {
        //     throw new RuntimeException("Failed to create HTTP client: " + e.getMessage(), e);
        // }
        try {
            // Load your truststore
            KeyStore trustStore = KeyStore.getInstance("PKCS12");
            try (FileInputStream fis = new FileInputStream("src/client.truststore")) {
                trustStore.load(fis, "changeit".toCharArray());
            }
            TrustManagerFactory tmf = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
            tmf.init(trustStore);
            SSLContext sslContext = SSLContext.getInstance("TLS");
            sslContext.init(null, tmf.getTrustManagers(), null);

            this.http = HttpClient.newBuilder()
                .sslContext(sslContext)
                .build();
        } catch (Exception e) {
            throw new RuntimeException("Failed to create HTTP client: " + e.getMessage(), e);
        }
    }

    public String chat(List<Message> history) throws Exception {
        JSONObject root = new JSONObject();
        root.put("model", "llama3");
        root.put("stream", false);

        JSONArray messages = new JSONArray();
        for (Message m : history) {
            JSONObject node = new JSONObject();
            node.put("role", switch (m.role) {
                case USER -> "user";
                case ASSISTANT -> "assistant";
                case SYSTEM -> "system";
            });
            node.put("content", m.content);
            messages.put(node);
        }
        root.put("messages", messages);

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create(baseUrl + "/api/chat"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(root.toString()))
                .build();

        HttpResponse<String> resp = http.send(req, HttpResponse.BodyHandlers.ofString());
        JSONObject responseJson = new JSONObject(resp.body());
        // System.out.println("Ollama raw response: " + resp.body()); // TODO remove debug print
        return responseJson.getJSONObject("message").getString("content");
    }

    public boolean isAvailable() {
        try {
            HttpRequest req = HttpRequest.newBuilder()
                    .uri(URI.create(baseUrl + "/api/tags"))
                    .GET()
                    .build();
            HttpResponse<String> resp = http.send(req, HttpResponse.BodyHandlers.ofString());
            return resp.statusCode() == 200;
        } catch (Exception e) {
            System.out.println("Error checking availability: " + e.getMessage());
            return false;
        }
    }
}
