import java.io.BufferedReader;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

public class UserDatabase {
    private final Map<String, String> users = new HashMap<>();

    public UserDatabase(String filename) throws IOException {
        loadUsers(filename);
    }

    private void loadUsers(String filename) throws IOException {
        try (BufferedReader reader = new BufferedReader(new FileReader(filename))) {
            String line;
            while ((line = reader.readLine()) != null) {
                String[] parts = line.split(",");
                if (parts.length == 2) {
                    users.put(parts[0].trim(), parts[1].trim());
                }
            }
        } catch (IOException e) {
            System.err.println("Error loading user database: " + e.getMessage());
        }
    }

    public boolean authenticate(String username, String password) {
        String storedHash = users.get(username);
        if (storedHash == null) return false; 
        String inputHash = hashPassword(password); 
        return storedHash.equals(inputHash); 
    }

    private String hashPassword(String password) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
            byte[] hash = md.digest(password.getBytes());
            StringBuilder sb = new StringBuilder();
            for (byte b : hash) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (Exception e) {
            throw new RuntimeException("Hashing error", e);
        }
    }

    public void registerUser(String username, String password) throws IOException {
        if (users.containsKey(username)) {
            throw new IllegalArgumentException("Username already exists");
        }
        String hashedPassword = hashPassword(password);
        users.put(username, hashedPassword);
        try (FileWriter fw = new FileWriter("src/users.txt", true)) {
            fw.write("\n" + username + "," + hashedPassword + "\n");
        }
    }

    public static void main(String[] args) throws IOException {
        UserDatabase db = new UserDatabase("users.txt");
        System.out.println("Pombo com password123: " + db.authenticate("pombo", "password123")); 
        System.out.println("Gueno com securepass: " + db.authenticate("gueno", "securepass"));    
    }
}