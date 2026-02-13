import time
from influxdb import InfluxDBClient
from statistics import mean
from openant.easy.node import Node
from openant.devices import ANTPLUS_NETWORK_KEY
from openant.devices.bike_speed_cadence import (
    BikeSpeedCadence,
    BikeSpeedData,
    BikeCadenceData,
)
from openant.devices.power_meter import PowerMeter, PowerData

# Configuration
WHEEL_CIRCUMFERENCE_M = 2.1
RECORDING_DURATION = 10
MIN_POWER_THRESHOLD = 0  # Watts - minimum power to consider as "pedaling"

# Data buffers
speed_values = []
cadence_values = []
power_values = []
power_cadence_values = []

def main(device_id=0):
    # Initialize ANT+ node
    node = Node()
    node.set_network_key(0x00, ANTPLUS_NETWORK_KEY)

    # Initialize InfluxDB client
    client = InfluxDBClient(host='localhost', port=8086)
    client.switch_database('trainerdata')

    # Speed & Cadence device
    bsc = BikeSpeedCadence(node, device_id=device_id)

    def on_bsc_found():
        print("BikeSpeedCadence sensor found")

    def on_bsc_data(page, page_name, data):
        try:
            if isinstance(data, BikeSpeedData):
                speed = data.calculate_speed(WHEEL_CIRCUMFERENCE_M)
                if speed is not None:
                    speed_values.append(speed)
                    print(f"Speed: {speed:.2f} km/h")

            elif isinstance(data, BikeCadenceData):
                cadence = data.cadence
                if cadence is not None:
                    cadence_values.append(cadence)
                    print(f"Cadence: {cadence:.2f} rpm")

        except Exception as e:
            print(f"BSC ERROR: {e}")

    bsc.on_found = on_bsc_found
    bsc.on_device_data = on_bsc_data

    # PowerMeter device
    power = PowerMeter(node, device_id=0)

    def on_power_found():
        print("PowerMeter sensor found")

    def on_power_data(page, page_name, data):
        try:
            if isinstance(data, PowerData):
                power_w = data.instantaneous_power
                cadence_p = data.cadence
                
                if power_w is not None:
                    print(f"Power: {power_w} W", end='')
                    if cadence_p is not None:
                        print(f", Cadence: {cadence_p} rpm")
                        power_cadence_values.append(cadence_p)
                    else:
                        print("")
                    
                    power_values.append(power_w)

        except Exception as e:
            print(f"PowerMeter ERROR: {e}")

    power.on_found = on_power_found
    power.on_device_data = on_power_data

    try:
        print("=" * 60)
        print("Starting ANT+ devices...")
        print(f"Start pedaling (power > {MIN_POWER_THRESHOLD}W) to begin {RECORDING_DURATION}-second recording")
        print("The program will continue running for multiple sessions")
        print("=" * 60)
        
        node.start()
        bsc.open()
        power.open()
        
        print("Channels opened, waiting for power data...")

        while True:
            # Wait for pedaling to start (power > threshold)
            while True:
                if power_values and power_values[-1] > MIN_POWER_THRESHOLD:
                    start_time = time.time()
                    print(f"\n!!! PEDALING DETECTED - STARTING {RECORDING_DURATION} SECOND RECORDING !!!")
                    print(f"Recording started at: {time.strftime('%H:%M:%S', time.localtime(start_time))}")
                    break
                time.sleep(0.1)

            # Recording session
            while (time.time() - start_time) < RECORDING_DURATION:
                elapsed = time.time() - start_time
                remaining = max(0, RECORDING_DURATION - elapsed)
                if int(elapsed) % 1 == 0:
                    print(f"Recording progress: {elapsed:.1f}s elapsed, {remaining:.1f}s remaining")
                time.sleep(0.1)

            # Session complete
            print("\nRecording duration reached!")
            calculate_and_display_averages(client)
            
            # Reset for next session
            speed_values.clear()
            cadence_values.clear()
            power_values.clear()
            power_cadence_values.clear()
            print("\nReady for next session...\n")

    except KeyboardInterrupt:
        print("\nProgram interrupted by user")
    finally:
        print("Cleaning up...")
        bsc.close_channel()
        power.close_channel()
        node.stop()
        print("Program terminated")

def calculate_and_display_averages(client):
    """Calculate and display the averages from collected data"""
    # Compute averages
    avg_speed = mean(speed_values) if speed_values else None
    avg_cadence = mean(cadence_values) if cadence_values else None
    avg_power = mean(power_values) if power_values else None
    avg_power_cadence = mean(power_cadence_values) if power_cadence_values else None

    # Display results
    print("\n" + "=" * 60)
    print(f"{RECORDING_DURATION}-SECOND RECORDING RESULTS")
    print("=" * 60)
    print(f"Average Speed: {avg_speed:.2f} km/h" if avg_speed is not None else "No speed data")
    print(f"Average Cadence: {avg_cadence:.2f} rpm" if avg_cadence is not None else "No cadence data")
    print(f"Average Power: {avg_power:.2f} W" if avg_power is not None else "No power data")
    print(f"Average Power Cadence: {avg_power_cadence:.2f} rpm" if avg_power_cadence is not None else "No power cadence data")
    print(f"Readings taken - Speed: {len(speed_values)}, Cadence: {len(cadence_values)}, Power: {len(power_values)}")
    print("=" * 60)

    # Write to InfluxDB
    fields = {}
    if avg_speed is not None: fields["avg_speed"] = avg_speed
    if avg_cadence is not None: fields["avg_cadence"] = avg_cadence
    if avg_power is not None: fields["avg_power"] = avg_power
    if avg_power_cadence is not None: fields["avg_power_cadence"] = avg_power_cadence

    if fields:
        client.write_points([{
            "measurement": "trainer_sessions",
            "time": int(time.time() * 1e9),  # Current time in nanoseconds
            "fields": fields
        }])
        print("Session data written to InfluxDB")

if __name__ == "__main__":
    main()