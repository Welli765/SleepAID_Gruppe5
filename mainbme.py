from bme680 import *
from machine import I2C, Pin, UART
import time
import ujson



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
        except:
            print("oopsie doopsie")
            time.sleep(1)