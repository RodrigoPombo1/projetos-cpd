import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

public class Room {
    private final String name;
    private final List<ClientHandler> listeners = new ArrayList<>();
    private final Lock listenersLock = new ReentrantLock();
    private final Lock lock = new ReentrantLock();

    public Room(String name) {
        this.name = name;
    }

    public void addListener(ClientHandler handler) {
        listenersLock.lock();
        try {
            listeners.add(handler);
        } catch (Exception e) {
            System.out.println("Error adding listener: " + e.getMessage());
        } finally {
            listenersLock.unlock();
        }
    }

    public void removeListener(ClientHandler handler) {
        listenersLock.lock();
        try {
            listeners.remove(handler);
        } catch (Exception e) {
            System.out.println("Error removing listener: " + e.getMessage());
        } finally {
            listenersLock.unlock();
        }
    }

    public void broadcast(String message) {
        listenersLock.lock();
        try {
            for (ClientHandler handler : listeners) {
                handler.sendMessage(message);
            }
        } catch (Exception e) {
            System.out.println("Error broadcasting message: " + e.getMessage());
        } finally {
            listenersLock.unlock();
        }
    }

    public String getName() {
        return name;
    }
}