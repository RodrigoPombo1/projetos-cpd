import org.json.JSONArray;
import org.json.JSONObject;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.List;

public class OllamaClient {
    private final HttpClient http;
    private final String baseUrl;

    public OllamaClient(String baseUrl) {
        this.baseUrl = baseUrl;
        this.http = HttpClient.newHttpClient();
    }

    public String chat(List<Message> history) throws Exception {
        JSONObject root = new JSONObject();
        root.put("model", "llama3");
        root.put("stream", false);

        JSONArray messages = new JSONArray();
        for (Message m : history) {
            JSONObject node = new JSONObject();
            node.put("role", m.role == Message.Role.USER ? "user" : "assistant");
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
