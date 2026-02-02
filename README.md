# DHT22 Temperature and Humidity Sensor

Script to run a dht22 temperature and humidity sensor with Raspberry Pi Pico 2W.

## Project Structure

- **experiments/** - Development scripts used during the project
- **testserver/** - Script for running a test server (alternative to real koubachi-pyserver)
- **3dprinting/** - The 3mf model and some images of the final print. If you need the 3d model in an other format, I can send it to you

## How to Use

### Setup
1. Flash your Pico with MicroPython
2. Create a `secrets.py` file with your WLAN credentials:
   ```python
   WIFI_SSID = 'your_ssid'
   WIFI_PASSWORD = 'your_password'
   ```
3. Upload the following files to your Pico:
   - `picozero.py` (library)
   - `dht22.py`
   - `main.py`
   - `secrets.py` (with your credentials)

### Running
- Use VSCode to run the scripts on the Pico
- Once uploaded, the program will automatically run on power/boot
