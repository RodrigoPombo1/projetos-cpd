public class Message {
    public enum Role { USER, ASSISTANT, SYSTEM }
    public final Role role;
    public final String content;

    public Message(Role role, String content) {
        this.role = role;
        this.content = content;
    }
}