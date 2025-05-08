import java.security.MessageDigest;

public class PasswordHasher {
    public static void main(String[] args) {
        if (args.length < 1) {
            System.out.println("Usage: java PasswordHasher <password>");
            return;
        }
        String password = args[0];
        String hashed = hashPassword(password);
        System.out.println("Hashed password: " + hashed);
    }

    private static String hashPassword(String password) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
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
}