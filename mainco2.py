
"""Example usage basic driver CCS811.py"""

from machine import Pin, I2C, UART
import time
import CCS811
import sys, uselect


uart = UART(2, 9600, tx=17,rx=16)
uart.init(9600, bits=8, parity = None, stop=1)





duration = 10 # Mængden af sekunder scriptet skal køre
t_start = time.time() #Start for programstart der bliver gemt i en variabel.


#time.ticks_diff(time.ticks_ms(), t_start) < duration * 1000:


def main():
    i2c = I2C(scl=Pin(18), sda=Pin(19))
    # Adafruit sensor breakout has i2c addr: 90; Sparkfun: 91
    s = CCS811.CCS811(i2c=i2c, addr=90)
    time.sleep(1)
    while True:
        if s.data_ready():
            print('edwdwCO2: %d ppm, TVOC: %d ppb' % (s.eCO2, s.tVOC))
            time.sleep(1)
            uart.write(str(s.eCO2))
            print('Sendt CO2 ppm')
            time.sleep(1)
            
            


main()

"""
def main():
    i2c = I2C(scl=Pin(18), sda=Pin(19))
    # Adafruit sensor breakout has i2c addr: 90; Sparkfun: 91
    s = CCS811.CCS811(i2c=i2c, addr=90)
    time.sleep(1)
    
    
    
while time.ticks_diff(time.ticks_ms(), t_start) < duration * 1000:
    if s.data_ready():
        print('eCO2: %d ppm, TVOC: %d ppb' % (s.eCO2, s.tVOC))
        time.sleep(1)
"""       


