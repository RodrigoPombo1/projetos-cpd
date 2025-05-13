public class Session {
    private final String username;
    private String currentRoom;

    public Session(String username) {
        this.username = username;
        this.currentRoom = null;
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
}