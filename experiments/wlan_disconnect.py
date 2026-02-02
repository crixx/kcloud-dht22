# Bibliotheken laden
import network
import time

print('WLAM-Verbindung trennen')
    
# Ländereinstellung
network.country('CH')

# Client-Betrieb
wlan = network.WLAN(network.STA_IF)

# WLAN-Verbindung beenden
if wlan.isconnected():
    wlan.disconnect()
    time.sleep(2)
    print('WLAN-Verbindung beendet')

# WLAN-Verbindungsstatus