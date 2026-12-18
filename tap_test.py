# Test whether the MPU-6050 can detect a tap.

from machine import Pin, I2C
import struct
import time

# Shared sensor setup for both tests.
i2c = I2C(0, sda=Pin(11), scl=Pin(12), freq=100_000)
MPU_ADDRESS = 0x68

i2c.writeto_mem(MPU_ADDRESS, 0x6B, b"\x00")  # Wake up the sensor
i2c.writeto_mem(MPU_ADDRESS, 0x1C, b"\x00")  # Select the ±2 g range
time.sleep_ms(100)


def detectTap():
    while True:
        # Print the highest acceleration measured over 200 ms.
        peak_g = 0
        start = time.ticks_ms()

        while time.ticks_diff(time.ticks_ms(), start) < 200:
            data = i2c.readfrom_mem(MPU_ADDRESS, 0x3B, 6)
            x, y, z = struct.unpack(">hhh", data)
            total_g = (x*x + y*y + z*z) ** 0.5 / 16384
            peak_g = max(peak_g, total_g)
            time.sleep_ms(5)

        print("Peak acceleration: %.2f g" % peak_g)


def tapcounter():
    TAP_G = 1.50
    SETTLED_G = 1.10
    QUIET_MS = 200

    tap_count = 0
    ready = True
    quiet_since = None

    while True:
        data = i2c.readfrom_mem(MPU_ADDRESS, 0x3B, 6)
        x, y, z = struct.unpack(">hhh", data)
        total_g = (x*x + y*y + z*z) ** 0.5 / 16384
        now = time.ticks_ms()

        if ready:
            if total_g >= TAP_G:
                tap_count += 1
                print("Tap detected:", tap_count)
                ready = False
                quiet_since = None
        elif total_g > SETTLED_G:
            # The target is still vibrating, so restart the quiet timer.
            quiet_since = None
        elif quiet_since is None:
            quiet_since = now
        elif time.ticks_diff(now, quiet_since) >= QUIET_MS:
            ready = True

        time.sleep_ms(5)


# Uncomment the test you want to run.
# detectTap()   # Print peak acceleration readings
tapcounter()    # Count individual taps