import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.locks.Lock;
import java.util.concurrent.locks.ReentrantLock;

public class Room {
    private final String name;
    private final List<ClientHandler> listeners = new ArrayList<>();
    private final Lock lock = new ReentrantLock();

    public Room(String name) {
        this.name = name;
    }

    public void addListener(ClientHandler handler) {
        lock.lock();
        try {
            listeners.add(handler);
        } finally {
            lock.unlock();
        }
    }

    public void removeListener(ClientHandler handler) {
        lock.lock();
        try {
            listeners.remove(handler);
        } finally {
            lock.unlock();
        }
    }

    public void broadcast(String message) {
        lock.lock();
        try {
            for (ClientHandler handler : listeners) {
                handler.sendMessage(message);
            }
        } finally {
            lock.unlock();
        }
    }

    public String getName() {
        return name;
    }
}