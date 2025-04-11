/**
 * This class represents a sensor managed by the server.
 * It keeps track of all readings and calculates the average.
 */
public class Sensor {
    private int id;
    private float sum;
    private int count;

    public Sensor(int id) {
        this.id = id;
        this.sum = 0;
        this.count = 0;
    }

    /**
     * Adds a new reading to this sensor.
     * @param value The sensor reading value
     */
    public synchronized void addReading(float value) {
        sum += value;
        count++;
    }

    /**
     * Calculates the average of all readings.
     * @return The average value or 0 if no readings exist
     */
    public synchronized float getAverage() {
        if (count == 0) {
            return 0;
        }
        return sum / count;
    }

    /**
     * Gets the sensor ID.
     * @return The sensor ID
     */
    public int getId() {
        return id;
    }
}