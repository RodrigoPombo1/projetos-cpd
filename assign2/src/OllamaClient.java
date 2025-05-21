import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.List;

public class OllamaClient {
    private final HttpClient http;
    private final ObjectMapper mapper = new ObjectMapper();
    private final String baseUrl;

    public OllamaClient(String baseUrl) {
        this.baseUrl = baseUrl;
        this.http = HttpClient.newHttpClient();
    }

    public String chat(List<Message> history) throws Exception {
        ObjectNode root = mapper.createObjectNode();
        root.put("model", "llama3");
        root.put("stream", false);

        ArrayNode messages = root.putArray("messages");
        for (Message m : history) {
            ObjectNode node = mapper.createObjectNode();
            node.put("role", m.role == Message.Role.USER ? "user" : "assistant");
            node.put("content", m.content);
            messages.add(node);
        }

        HttpRequest req = HttpRequest.newBuilder()
                .uri(URI.create(baseUrl + "/api/chat"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(mapper.writeValueAsString(root)))
                .build();

        HttpResponse<String> resp = http.send(req, HttpResponse.BodyHandlers.ofString());
        return ((ObjectNode) mapper.readTree(resp.body()))
                .get("message")
                .get("content")
                .asText();
    }
}

class Message {
    enum Role { USER, ASSISTANT }
    final Role role;
    final String content;

    public Message(Role role, String content) {
        this.role = role;
        this.content = content;
    }
}
