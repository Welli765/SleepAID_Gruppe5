import json
import psycopg2
import serial

# Connect til esp serial port
ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=10)

# Connect to psql
conn = psycopg2.connect(
    host="localhost",
    database="sleep_aid",
    user="postgres",
    password="yoga1234",
    port=5432
)

print("connected til ESP32 og database")

try:
    while True:

        try:
            # Læse JSON fra ESP og psql
##Vi bruger ser.readline fordi dette læser hele linjen indtil en EOL (end of life) ankommer, hvis
#vi brugte ser.read(x) vil x stå for antal byte og vi vil kun læse de bytes der er
            line = ser.readline().decode('utf-8').strip()

            if line == "":
                continue

         ## Convater JSON til en Python dictionary
            data = json.loads(line)

        ###### Check that received data is a dictionary
            assert isinstance(data, dict), "Data er ikke JSON!"

            ## Kontrolere at alle values er der
            assert "co2_ppm" in data, "Ingen CO2 data"
            assert "temperature" in data, "Ingen temperatur data"
            assert "window_status" in data, "Ingen status på vindue"

            # check data typer
            assert isinstance(data["co2_ppm"], (int, float)), "CO2 skal være et tal"
            assert isinstance(data["temperature"], (int, float)), "Temperatur skal være et tal"
            assert isinstance(data["window_status"], (int, float)), "Vinduesstatus skal være et tal"

            #Check at vi ikke for negative værdier
            assert data["co2_ppm"] >= 0, "Ugyldig CO2 værdi"
            assert 0 <= data["window_status"] <= 100, "Ugyldig vinduesstatus"

            # Insert data til vores database
            with conn.cursor() as command:

                command.execute(
                    """
                    INSERT INTO public.data
                    (co2_ppm, temperature, window_status)
                    VALUES (%s, %s, %s)
                    """,
                    (
                        data["co2_ppm"],
                        data["temperature"],
                        data["window_status"]
                    )
                )

            # Save
            conn.commit()

            print("Sensor data inserted:", data)

        except json.JSONDecodeError:
            print("Invalid JSON received")

        except AssertionError as msg:
            print("Data validation error:", msg)

except KeyboardInterrupt:
    print("stopped by user")

finally:
    conn.close()
    ser.close()
    print("Connections closed")
