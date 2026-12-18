from machine import Pin, I2C
import random
import struct
import time

# MPU-6050 on A4/A5 and external LED on D2.
i2c = I2C(0, sda=Pin(11), scl=Pin(12), freq=100_000)
led = Pin(5, Pin.OUT, value=0)

MPU_ADDRESS = 0x68
TAP_G = 1.50
TIMEOUT_MS = 3000

i2c.writeto_mem(MPU_ADDRESS, 0x6B, b"\x00")  # Wake the sensor
i2c.writeto_mem(MPU_ADDRESS, 0x1C, b"\x00")  # Use the ±2 g range
time.sleep_ms(100)


def tap_detected():
    data = i2c.readfrom_mem(MPU_ADDRESS, 0x3B, 6)
    x, y, z = struct.unpack(">hhh", data)
    total_g = (x*x + y*y + z*z) ** 0.5 / 16384
    return total_g >= TAP_G


def run_trial():
    print("Ready. Tap the target when the LED turns on.")

    # Watch for early taps during a random 2–4 second wait.
    delay_ms = 2000 + random.getrandbits(11)
    wait_start = time.ticks_ms()

    while time.ticks_diff(time.ticks_ms(), wait_start) < delay_ms:
        if tap_detected():
            print("Early tap! You tapped before the light.")
            return
        time.sleep_ms(5)

    led.on()
    cue_time = time.ticks_ms()

    while True:
        tapped = tap_detected()
        elapsed_ms = time.ticks_diff(time.ticks_ms(), cue_time)

        if elapsed_ms >= TIMEOUT_MS:
            led.off()
            print("Miss. No tap within 3 seconds.")
            return

        if tapped:
            led.off()
            print("Reaction time:", elapsed_ms, "ms")

            if elapsed_ms > 300:
                print("Slower than Messi!")
            elif elapsed_ms > 200:
                print("Slower than Ronaldo!")
            else:
                print("Faster than Ronaldo!")

            return

        time.sleep_ms(5)


try:
    run_trial()
finally:
    led.off()