
from machine import PWM, Pin, UART
from time import sleep, ticks_ms, ticks_diff

import network
import espnow
import time
import json

uart = UART(2, 9600, tx=17, rx=16)
uart.init(9600, bits=8, parity=None, stop=1)

last_stats_time = time.time()
stats_interval = 10

sta = network.WLAN(network.STA_IF)
sta.active(True)
sta.config(channel=1)
sta.disconnect()

e = espnow.ESPNow()

# try:
#     e.active(True)
# except OSError as err:
#     print("Failed to initialize ESP-NOW:", err)
#     raise

#sender_mac = b'\x68\x25\xdd\xf0\xcb\x18'

#print("Listening for ESP-NOW messages...")

# FAN
fan = PWM(Pin(22), freq=100)

MAX_DUTY = 65535

def set_fan(speed):
    speed = max(0, min(speed, 100))
    duty = int(speed * MAX_DUTY / 100)
    fan.duty_u16(duty)


# PID CONTROLLER
class PIDController:
    def __init__(self, Kp, Ki, Kd, setpoint):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint
        self.previous_error = 0
        self.integral = 0

    def compute(self, process_variable, dt):

        error = process_variable - self.setpoint

        P_out = self.Kp * error

        self.integral += error * dt
        I_out = self.Ki * self.integral

        derivative = (error - self.previous_error) / dt
        D_out = self.Kd * derivative

        output = P_out + I_out + D_out

        self.previous_error = error

        return output


setpoint = 400  # CO2 setpoint i ppm

pid = PIDController(0.1, 0, 0.1, setpoint)

last_time = ticks_ms()


# servo som er dependent på motor
servo = PWM(Pin(21), freq=50)

def set_window(speed):

    speed = max(0, min(speed, 100))

    angle = speed * 90 / 100 # window range (0-90) based on motor speed range (0-100)

    pulse_us = 1639 + (angle / 180) * 6553 #500us = 0 degrees og 2500us = 180 degrees det betyder at 90 dergrees = 1500us

    duty = int(pulse_us * 65535 / 20000)# vi bruger 20000 fordi servo arbejder på en 50kh range

    servo.duty_u16(duty)


# MAIN LOOP
print("venter på CO2 data")

while True:

    #try:
     #   host, msg = e.recv(10000)

      #  if msg is None:
       #     continue

        # Decode incoming JSON
        #data = json.loads(msg.decode())

        # Extract CO2 concentration
        #co2_ppm = float(data["co2_ppm"])

        #print(co2_ppm, "PPM")

        # Calculate time difference
    if uart.any():
        sleep(1)
        data = uart.read()
        
                
        #print('modtaget:',data)
        
            
        sleep(1)
        
        try:
            data1 = int(data)
            print(data1)
            if data1 >= 400: 
                current_time = ticks_ms()
                dt = ticks_diff(current_time, last_time) / 1000
                last_time = current_time

                if dt <= 0:
                    dt = 0.01

           
                motor_speed = pid.compute(data1, dt)
                print("data", data1)

            # Limit output to 0-100%
                motor_speed = max(0, min(motor_speed, 100))

            # Control fan
                set_fan(motor_speed)

            # Control window
                set_window(motor_speed)

                print("Fan speed:", motor_speed, "%")
    #             print("Window:", angle, "degrees")

                time.sleep(0.05)

        except ValueError as err:
            print("Invalid JSON:", err)

        except (KeyError, TypeError) as err:
            print("Invalid CO2 data:", err)

        except KeyboardInterrupt:
            print("Stopping system...")

            fan.duty_u16(0)
            servo.duty_u16(0)

            e.active(False)
            sta.active(False)

            break
