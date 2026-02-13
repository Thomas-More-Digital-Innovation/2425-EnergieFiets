import time
import threading
import numpy as np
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
counter_timeout = 0

# Arrays to store values
speed_array = []
cadence_array = []
power_array = []
power_cadence_array = []

def main(device_id=0):
    global latest_speed, latest_cadence, latest_power, latest_power_cadence
    global speed_array, cadence_array, power_array, power_cadence_array
    global counter_timeout

    node = Node()
    node.set_network_key(0x00, ANTPLUS_NETWORK_KEY)

    client = InfluxDBClient(host='localhost', port=8086)
    client.switch_database('trainerdata')

    # Speed & Cadence
    bsc = BikeSpeedCadence(node, device_id=device_id)

    def on_bsc_found():
        print("BikeSpeedCadence found")

    def on_bsc_data(page, page_name, data):
        global latest_speed, latest_cadence, speed_array, cadence_array
        try:
            if isinstance(data, BikeSpeedData):
                latest_speed = data.calculate_speed(WHEEL_CIRCUMFERENCE_M)
            elif isinstance(data, BikeCadenceData):
                latest_cadence = data.cadence

            speed_to_write = latest_speed if latest_speed is not None else 0.0
            cadence_to_write = latest_cadence if latest_cadence is not None else 0.0

            speed_array.append(speed_to_write)
            cadence_array.append(cadence_to_write)
            #print(f"Speed: {speed_to_write:.2f} m/s")

            client.write_points([{
                "measurement": "trainer",
                "fields": {
                    "speed": speed_to_write,
                    "cadence": cadence_to_write
                }
            }])
        except Exception as e:
            print(f"BSC error: {e}")

    bsc.on_found = on_bsc_found
    bsc.on_device_data = on_bsc_data

    # PowerMeter
    power = PowerMeter(node, device_id=0)

    def on_power_found():
        print("PowerMeter found")

    def on_power_data(page, page_name, data):
        global latest_power, latest_power_cadence, power_array, power_cadence_array
        try:
            if isinstance(data, PowerData):
                latest_power = data.instantaneous_power
                latest_power_cadence = data.cadence

                power_to_write = latest_power if latest_power is not None else 0
                cadence_power_to_write = latest_power_cadence if latest_power_cadence is not None else 0

                power_array.append(power_to_write)
                power_cadence_array.append(cadence_power_to_write)

                client.write_points([{
                    "measurement": "trainer",
                    "fields": {
                        "power": power_to_write,
                        "cadence_power": cadence_power_to_write
                    }
                }])
        except Exception as e:
            print(f"PowerMeter error: {e}")

    power.on_found = on_power_found
    power.on_device_data = on_power_data

    try:
        print("Starting ANT+ devices...")
        # Start node in a separate thread to prevent blocking
        threading.Thread(target=node.start, daemon=True).start()
        #bsc.open()
        #power.open()

        while True:
            time.sleep(1)
            print(counter_timeout)
            if counter_timeout < 30:
                counter_timeout += 1
            else:
                speed_array_np = np.array(speed_array)
                cadence_array_np = np.array(cadence_array)
                power_array_np = np.array(power_array)
                power_cadence_array_np = np.array(power_cadence_array)
                print(np.mean(speed_array_np))
                print("Final data arrays saved.")
                break

    except KeyboardInterrupt:
        print("Shutting down...")

    finally:
        bsc.close_channel()
        power.close_channel()
        node.stop()

if __name__ == "__main__":
    main()
