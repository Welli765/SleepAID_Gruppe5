from bme680 import *
from machine import I2C, Pin, UART
import time
import ujson
import network
import espnow

sta = network.WLAN(network.STA_IF)
sta.active(True)
sta.config(channel=1)
sta.disconnect()

e = espnow.ESPNow()

peer = b'\x0C\xB8\x15\xC3\x6E\x9C'


try:
    e.active(True)
except OSError as err:
    print("Failed to initialize ESP-NOW:", err)
    raise

e.add_peer(peer)


uart = UART(2, 9600, tx=17, rx=16)
uart.init(9600, bits=8, parity=None, stop=1)

uart.write('start')
print("starting")


bme = BME680_I2C(I2C(-1, Pin(18), Pin(19)))

while True:
    datatemp = round(bme.temperature)
    datahum = round(bme.humidity)
    datapres = round(bme.pressure)
    datagas = round(bme.gas)
    print(datatemp, datahum, datapres,datagas)
    if uart.any():
        data = uart.read()
        print('modtaget:',data)
        try:
            
            data1 = int(data)
        
            sensorjson = {
                "co2_ppm": data1,
                "temperature": datatemp,
                #"humidity": datahum,
                #"pressure": datapres,
                #"gas": datagas
                "window_status": 50
               }
            dump = ujson.dumps(sensorjson)
            print(dump)
            time.sleep(1)
            for i in range(1000):
                e.send(peer, str(i), True)
                time.sleep(1)
        except Exception as e:
            print("oopsie doopsie",e)
            time.sleep(1)