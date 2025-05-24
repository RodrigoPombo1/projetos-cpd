public class Session {
    private final String username;
    private String currentRoom;
    private final long createdAt;

    public Session(String username) {
        this.username = username;
        this.currentRoom = null;
        this.createdAt = System.currentTimeMillis();
    }

    public String getUsername() {
        return username;
    }

    public String getCurrentRoom() {
        return currentRoom;
    }

    public void setCurrentRoom(String room) {
        this.currentRoom = room;
    }

    public long getCreatedAt() {
        return createdAt;
    }
}