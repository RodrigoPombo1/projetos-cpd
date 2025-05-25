import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

public class AiRoom extends Room {
    private final List<Message> history = new ArrayList<>();
    private final Lock historyLock = new ReentrantLock();
    private final OllamaClient ollama;

    public AiRoom(String name, OllamaClient ollama, String prompt) {
        super(name);
        this.ollama = ollama;
        history.add(new Message(Message.Role.SYSTEM, prompt));
    }

    public AiRoom(String name, OllamaClient ollama) {
        this(name, ollama, "You are a helpful AI assistant."); 
    }

    public void onUserMessage(String username, String content) {
        String userLine = username + ": " + content;

        historyLock.lock();
        try {
            history.add(new Message(Message.Role.USER, content));
        } catch (Exception e) {
            System.out.println("Error adding user message to history: " + e.getMessage());
        } finally {
            historyLock.unlock();
        }
        super.broadcast(userLine);

        List<Message> snapshot;
        historyLock.lock();
        try {
            snapshot = new ArrayList<>(history);
        } catch (Exception e) {
            System.out.println("Error creating snapshot of history: " + e.getMessage());
            snapshot = new ArrayList<>(); // TODO check if it's ok to do this
        } finally {
            historyLock.unlock();
        }

        String botReply;
        try {
            botReply = ollama.chat(snapshot);
        } catch (Exception e) {
            botReply = "[Bot error: " + e.getMessage() + "]";
        }

        historyLock.lock();
        try {
            history.add(new Message(Message.Role.ASSISTANT, botReply));
        } catch (Exception e) {
            System.out.println("Error adding bot reply to history: " + e.getMessage());    
        } finally {
            historyLock.unlock();
        }
        super.broadcast("Bot: " + botReply);
    }
}
