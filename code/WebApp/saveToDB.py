import time
import sqlite3
import numpy as np
from influxdb import InfluxDBClient
from datetime import datetime, timedelta

def haal_naam_op():
    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('SELECT naam, email FROM temp_naam ORDER BY id DESC LIMIT 1')
    result = c.fetchone()
    conn.close()
    if result:
        return result[0], result[1]
    else:
        return None, None

def sla_resultaat_op(naam, email, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power):
    conn = sqlite3.connect('trainer.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO resultaten (naam, email, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power)
        VALUES (?, ?, ?, ?, ?)
    ''', (naam, email, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power))
    conn.commit()
    conn.close()

def main():
    print("Waiting 30 seconds before processing data...")
    time.sleep(35)

    naam, email = haal_naam_op()
    if not naam or not email:
        print("No naam/email found in temp_naam, aborting.")
        return

    client = InfluxDBClient(host='localhost', port=8086)
    client.switch_database('trainerdata')

    now = datetime.utcnow()
    start_time = now - timedelta(seconds=30)
    start_time_iso = start_time.isoformat() + 'Z'

    query = f"""
        SELECT "speed", "cadence", "power"
        FROM "trainer"
        WHERE time > '{start_time_iso}'
    """

    try:
        result = client.query(query)
        points = list(result.get_points())
        if not points:
            print("No data found in InfluxDB for the last 30 seconds.")
            return

        speed_array = [p.get('speed', 0) or 0 for p in points]
        cadence_array = [p.get('cadence', 0) or 0 for p in points]
        power_array = [p.get('power', 0) or 0 for p in points]

        #Gemiddelde
        #gemiddelde_snelheid = float(np.mean(speed_array)) if speed_array else 0.0
        #gemiddelde_cadence = float(np.mean(cadence_array)) if cadence_array else 0.0
        #gemiddelde_power = float(np.mean(power_array)) if power_array else 0.0

        #Maximum
        gemiddelde_snelheid = float(np.max(speed_array)) if speed_array else 0.0
        gemiddelde_cadence = float(np.max(cadence_array)) if cadence_array else 0.0
        gemiddelde_power = float(np.max(power_array)) if power_array else 0.0

        sla_resultaat_op(naam, email, gemiddelde_snelheid, gemiddelde_cadence, gemiddelde_power)
        print(f"Saved averages for {naam} ({email}): Speed={gemiddelde_snelheid:.2f}, Cadence={gemiddelde_cadence:.2f}, Power={gemiddelde_power:.2f}")

    except Exception as e:
        print(f"Error querying InfluxDB or saving to DB: {e}")

if __name__ == "__main__":
    main()
