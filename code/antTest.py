#Streams every reading continuously, doesn't calculate session averages
import time
from influxdb import InfluxDBClient
from openant.easy.node import Node
from openant.devices import ANTPLUS_NETWORK_KEY
from openant.devices.bike_speed_cadence import (
    BikeSpeedCadence,
    BikeSpeedData,
    BikeCadenceData,
)
from openant.devices.power_meter import PowerMeter, PowerData

WHEEL_CIRCUMFERENCE_M = 0.3

# Global values
latest_speed = None
latest_cadence = None
latest_power = None
latest_power_cadence = None

# Create initial client
def create_influxdb_client():
    client = InfluxDBClient(host='localhost', port=8086)
    client.switch_database('trainerdata')
    return client

client = create_influxdb_client()

def write_with_retries(data, retries=3):
    global client
    for attempt in range(retries):
        try:
            client.write_points(data)
            return True
        except Exception as e:
            print(f"[InfluxDB Write Error] Attempt {attempt+1}/{retries}: {e}")
            try:
                client = create_influxdb_client()
            except Exception as reconnect_error:
                print(f"[Reconnect Failed] {reconnect_error}")
            time.sleep(2)
    return False

def main(device_id=0):
    global latest_speed, latest_cadence, latest_power, latest_power_cadence

    node = Node()
    node.set_network_key(0x00, ANTPLUS_NETWORK_KEY)

    # Speed & Cadence
    bsc = BikeSpeedCadence(node, device_id=device_id)

    def on_bsc_found():
        print("BikeSpeedCadence found")

    def on_bsc_data(page, page_name, data):
        global latest_speed, latest_cadence

        try:
            if isinstance(data, BikeSpeedData):
                latest_speed = data.calculate_speed(WHEEL_CIRCUMFERENCE_M)
            elif isinstance(data, BikeCadenceData):
                latest_cadence = data.cadence

            speed_to_write = latest_speed if latest_speed is not None else 0.0
            cadence_to_write = latest_cadence if latest_cadence is not None else 0.0

            point = [{
                "measurement": "trainer",
                "time": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                "fields": {
                    "speed": speed_to_write,
                    "cadence": cadence_to_write
                }
            }]
            write_with_retries(point)

        except Exception as e:
            print(f"[BSC Error] {e}")

    bsc.on_found = on_bsc_found
    bsc.on_device_data = on_bsc_data

    # PowerMeter
    power = PowerMeter(node, device_id=0)

    def on_power_found():
        print("PowerMeter found")

    def on_power_data(page, page_name, data):
        global latest_power, latest_power_cadence

        try:
            if isinstance(data, PowerData):
                latest_power = data.instantaneous_power
                latest_power_cadence = data.cadence

                power_to_write = latest_power if latest_power is not None else 0
                cadence_power_to_write = latest_power_cadence if latest_power_cadence is not None else 0

                point = [{
                    "measurement": "trainer",
                    "time": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                    "fields": {
                        "power": power_to_write,
                        "cadence_power": cadence_power_to_write
                    }
                }]
                write_with_retries(point)

        except Exception as e:
            print(f"[PowerMeter Error] {e}")

    power.on_found = on_power_found
    power.on_device_data = on_power_data

    try:
        print("Starting ANT+ devices...")
        node.start()
        bsc.open()
        power.open()

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("Shutting down...")

    finally:
        try:
            bsc.close_channel()
            power.close_channel()
            node.stop()
        except Exception as e:
            print(f"[Shutdown Error] {e}")

if __name__ == "__main__":
    main()
