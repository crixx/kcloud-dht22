"""
dht22.py

Script for a DHT22 (AM2302) sensor on Raspberry Pico W.

Wiring:
- VCC -> 3V3 is recommended when using the Pico (see notes below).
- GND -> GND
- DATA -> chosen GPIO pin (example uses GP15)
- Pull-up: many DHT22 breakout boards already include a 5.1k pull-up resistor between DATA and VCC and a capacitor between GND and VCC.

Important notes about VCC / DATA voltage:
- The raw DHT22 IC is specified for 3.3–6V in many modules, but some datasheets list 5V operation. Breakout modules often work at 3.3V as well.
- If you power the breakout at 5V, the onboard pull-up will pull the DATA line to 5V. DO NOT connect DATA directly to a Pico GPIO in that case — the Pico's GPIO is not 5V tolerant.
- Recommended approaches when using a Pico:
    - Power the breakout from the Pico's 3.3V rail so the DATA line is pulled to 3.3V (simplest and safest).
    - Or, if you must power the breakout with 5V, use a proper level shifter or remove/replace the onboard pull-up (advanced).
    - No external pull-up resistor is required if the breakout already includes it.

Notes:
- This script uses the built-in MicroPython `dht` module (works on Pico/Pico W).
"""

import time
import machine
import dht
import network
import urequests
from picozero import pico_led
from secrets import WIFI_SSID, WIFI_PASSWORD

# Change this to the GPIO pin you wired the DATA line to
DATA_PIN = 28  # GP28

# Read interval in seconds (sensor measure + send)
READ_INTERVAL = 600

# sensorId: use Pico unique id as hex string (stable and unique)
SENSOR_ID = ''.join('{:02x}'.format(b) for b in machine.unique_id())

# Backend endpoint
BACKEND_URL = f"http://raspberrypi:8005/v1/custom_devices/{SENSOR_ID}/readings"


sensor = dht.DHT22(machine.Pin(DATA_PIN))

def read_once():
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        print("Temperature: {:.1f} C   Humidity: {:.1f} %".format(temp, hum))
        # short LED blink on success
        pico_led.on()
        time.sleep(0.12)
        pico_led.off()
        return temp, hum
    except Exception as e:
        print("DHT22 read failed:", e)
        # two quick blinks for error
        for _ in range(2):
            pico_led.on()
            time.sleep(0.07)
            pico_led.off()
            time.sleep(0.07)
        return None, None


def connect_wifi(ssid, password, timeout=15):
    wlan = network.WLAN(network.STA_IF)
    if not wlan.active():
        wlan.active(True)
    if wlan.isconnected():
        return wlan
    wlan.connect(ssid, password)
    start = time.time()
    while not wlan.isconnected():
        if time.time() - start > timeout:
            raise RuntimeError('WiFi connect timeout')
        time.sleep(1)
    print('WiFi connected, IP:', wlan.ifconfig()[0])
    return wlan

def disconnect_wifi(wlan):
    if wlan and wlan.isconnected():
        wlan.disconnect()
        wlan.active(False)
        time.sleep(2)
        print('WiFi disconnected')

def http_post(url, data, timeout=10):
    try:
        resp = urequests.post(url, json=data)
        status = getattr(resp, 'status_code', getattr(resp, 'status', None))
        resp.close()
        return status
    except Exception as e:
        print('HTTP POST failed:', e)
        return None


def send_reading(temp, hum):  
    timestamp = 0 # int(time.time()) is not correct on Pico W without RTC sync, 0=override on backend
    payload = [
        {
            'timestamp': timestamp,
            'sensor_type': 'temperature',
            'value': float('{:.1f}'.format(temp)),
            'raw_value': int(round(temp))
        },
        {
            'timestamp': timestamp,
            'sensor_type': 'humidity',
            'value': float('{:.1f}'.format(hum)),
            'raw_value': float('{:.1f}'.format(hum))
        }
    ]
    
    print('Sending payload:', payload)
    status = http_post(BACKEND_URL, payload)
    print('POST status:', status)
    return status

def main():
    print("DHT22 starting — DATA pin: GP{}".format(DATA_PIN))
    print('Sensor ID:', SENSOR_ID)
    
    pico_led.on()
    time.sleep(0.5)
    pico_led.off()
    time.sleep(0.5)
    pico_led.on()
    time.sleep(0.5)
    pico_led.on()
    time.sleep(0.5)
    pico_led.off()
    
    # Try to connect Wi‑Fi (will raise on failure)
    try:
        wlan = connect_wifi(WIFI_SSID, WIFI_PASSWORD)
    except Exception as e:
        print('WiFi connect failed:', e)
        wlan = None

    try:
        while True:
            try:
                temp, hum = read_once()
                if temp is None:
                    # read failed; skip sending
                    time.sleep(READ_INTERVAL)
                    continue

                if wlan and wlan.isconnected():
                    send_reading(temp, hum)
                else:
                    # try to reconnect once and send
                    try:
                        wlan = connect_wifi(WIFI_SSID, WIFI_PASSWORD)
                        send_reading(temp, hum)
                    except Exception as e:
                        print('Skipping send, WiFi unavailable:', e)
            except Exception as e:
                print('Read/send loop error:', e)
            time.sleep(READ_INTERVAL)
    except KeyboardInterrupt:
        print('Interrupted by user (Ctrl+C)')
    finally:
        try:
            # disconnect_wifi(wlan)
            print('Here we would disconnect WiFi (disabled for faster testing), wifi chip may stay on until reboot.')
        except Exception as e:
            print('Error during WiFi disconnect:', e)


if __name__ == '__main__':
    main()
