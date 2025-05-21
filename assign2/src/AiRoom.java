import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

public class AiRoom extends Room {
    private static class ChatMessage {
        enum Role { USER, ASSISTANT }
        final Role role;
        final String content;

        ChatMessage(Role role, String content) {
            this.role = role;
            this.content = content;
        }
    }

    private final List<ChatMessage> history = new ArrayList<>();
    private final Lock historyLock = new ReentrantLock();
    private final OllamaClient ollama;

    public AiRoom(String name, OllamaClient ollama) {
        super(name);
        this.ollama = ollama;
    }

    public void onUserMessage(String username, String content) {
        String userLine = username + ": " + content;
        historyLock.lock();
        try {
            history.add(new ChatMessage(ChatMessage.Role.USER, content));
        } finally {
            historyLock.unlock();
        }
        super.broadcast(userLine);

        String botReply;
        try {
            botReply = ollama.chat(getHistorySnapshot());
        } catch (Exception e) {
            botReply = "[Bot error: " + e.getMessage() + "]";
        }

        historyLock.lock();
        try {
            history.add(new ChatMessage(ChatMessage.Role.ASSISTANT, botReply));
        } finally {
            historyLock.unlock();
        }
        super.broadcast("Bot: " + botReply);
    }

    private List<ChatMessage> getHistorySnapshot() {
        historyLock.lock();
        try {
            return new ArrayList<>(history);
        } finally {
            historyLock.unlock();
        }
    }
}
