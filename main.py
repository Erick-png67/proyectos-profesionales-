import network
import urequests
import time
import machine
import ujson
import random # Para simular los cambios de los nuevos sensores

SSID = "Tenda_9551B8"
PASSWORD = "11111111"

SERVER_RASPBERRY_V2B = "http://192.168.0.126:8266/sensor_data"

wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(SSID, PASSWORD)

print("Conectando al WiFi...")
while not wifi.isconnected():
    time.sleep(1)
    print("Esperando conexion...")

print("¡Conectado exitosamente con IP:", wifi.ifconfig()[0])

sensor_temp = machine.ADC(4)

print("--- TRANSMISION MULTI-SENSOR ACTIVADA ---")
while True:
    try:
        # Lectura del sensor de temperatura interno
        lectura = sensor_temp.read_u16() * (3.3 / 65535)
        temperatura = 27 - (lectura - 0.706) / 0.001721

        # Simulacion de los nuevos sensores requeridos
        luz_visible = random.randint(200, 800)      # Rango en Luxes
        luz_infrarroja = random.randint(100, 500)   # Rango de radiacion IR
        presion = round(1013.25 + random.uniform(-5.0, 5.0), 2) # Presion en hPa (Hectopascales)

        # Empaquetamos todos los datos juntos
        datos = {
            "temperatura": round(temperatura, 2),
            "humedad": 50,
            "luz_visible": luz_visible,
            "luz_infrarroja": luz_infrarroja,
            "presion": presion
        }
        
        print("Enviando ->", datos)

        json_string = ujson.dumps(datos)

        respuesta = urequests.post(
            SERVER_RASPBERRY_V2B,
            data=json_string,
            headers={'Content-Type': 'application/json'},
            timeout=2
        )
        
        print("OK! Status:", respuesta.status_code)
        respuesta.close()
        
    except Exception as e:
        print("Error de red o servidor:", e)

    # Espera de 1 segundo para transmision constante en tiempo real
    time.sleep(1)
