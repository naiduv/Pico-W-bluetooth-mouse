# BLE Mouse Remote with 6 Buttons
# Control mouse movement and clicks via BLE
# 
# Hardware: Connect buttons between GPIO pins and GND
# The internal pull-up resistors are used, so no external resistors needed
#
# Button Mapping:
#   GPIO 10 = Move Up
#   GPIO 11 = Move Down
#   GPIO 12 = Move Left
#   GPIO 13 = Move Right
#   GPIO 14 = Left Click
#   GPIO 15 = Right Click
#
# Device name: mouseExample

import sys
import aioble
import bluetooth
import machine
import uasyncio as asyncio
from micropython import const
import struct

# Button configuration: (GPIO pin, pad index, name)
# Pad indices match windows_client.py mapping
BUTTONS = [
    (10, 0, "Up"),      # GPIO 10 -> pad 0 = Move Up
    (11, 1, "Down"),    # GPIO 11 -> pad 1 = Move Down
    (12, 2, "Left"),    # GPIO 12 -> pad 2 = Move Left
    (13, 3, "Right"),   # GPIO 13 -> pad 3 = Move Right
    (14, 4, "L-Click"), # GPIO 14 -> pad 4 = Left Click
    (15, 5, "R-Click"), # GPIO 15 -> pad 5 = Right Click
]

# Initialize all buttons with internal pull-up
buttons = []
for gpio, pad, name in BUTTONS:
    pin = machine.Pin(gpio, machine.Pin.IN, machine.Pin.PULL_UP)
    buttons.append((pin, pad, name))

# Onboard LED for status
led = machine.Pin("LED", machine.Pin.OUT)

# BLE Configuration - must match windows_client.py
_GENERIC_ACCESS_UUID = bluetooth.UUID(0x1800)
_GENERIC_ATTR_UUID = bluetooth.UUID(0x1801)
_DEVICE_NAME_UUID = bluetooth.UUID(0x2A00)
_APPEARANCE_UUID = bluetooth.UUID(0x2A01)

_REMOTE_SERVICE_UUID = bluetooth.UUID("A5A5A5A5-FACE-1234-5678-00805F9B34FB")
_BUTTON_UUID = bluetooth.UUID("A5A5A5A5-FACE-1234-5678-00805F9B34FC")

_BLE_APPEARANCE_GENERIC = const(0)
ADV_INTERVAL_MS = 250_000

# Create BLE services
gap_service = aioble.Service(_GENERIC_ACCESS_UUID)
aioble.Characteristic(gap_service, _DEVICE_NAME_UUID, read=True, initial="mouseExample")
aioble.Characteristic(gap_service, _APPEARANCE_UUID, read=True, initial=struct.pack("<H", _BLE_APPEARANCE_GENERIC))

gatt_service = aioble.Service(_GENERIC_ATTR_UUID)

remote_service = aioble.Service(_REMOTE_SERVICE_UUID)
button_characteristic = aioble.Characteristic(
    remote_service, _BUTTON_UUID, read=True, notify=True, write=True
)

print('Registering BLE services...')
aioble.register_services(gap_service, gatt_service, remote_service)

# Global state
connected = False
connection = None


async def button_task():
    """Monitor all buttons and send BLE notifications"""
    global connection, connected
    
    # Track last state for each button (1 = not pressed with pull-up)
    last_states = [1] * len(buttons)
    
    while True:
        if not connected or connection is None:
            await asyncio.sleep_ms(100)
            continue
        
        # Check each button
        for i, (pin, pad, name) in enumerate(buttons):
            current_state = pin.value()
            
            # Button state changed
            if current_state != last_states[i]:
                if current_state == 0:  # Button pressed (pulled to GND)
                    print(f"{name} pressed (GPIO {BUTTONS[i][0]}) - sending pad {pad}")
                    data = bytes([pad])
                    button_characteristic.write(data)
                    if connection and connection.is_connected():
                        button_characteristic.notify(connection, data)
                else:  # Button released
                    print(f"{name} released")
                    # Send release signal
                    data = bytes([255])
                    button_characteristic.write(data)
                    if connection and connection.is_connected():
                        button_characteristic.notify(connection, data)
                
                last_states[i] = current_state
        
        await asyncio.sleep_ms(10)  # Check every 10ms


async def peripheral_task():
    """Handle BLE advertising and connections"""
    global connected, connection
    print('Starting BLE peripheral...')
    
    while True:
        connected = False
        connection = None
        print("Advertising as 'mouseExample'...")
        
        try:
            connection = await aioble.advertise(
                ADV_INTERVAL_MS,
                name="mouseExample",
                appearance=_BLE_APPEARANCE_GENERIC,
                services=[_GENERIC_ACCESS_UUID, _REMOTE_SERVICE_UUID]
            )
            print("Connection from", connection.device)
            connected = True
            print("Connected!")
            
            # Keep connection alive
            while connection.is_connected():
                await asyncio.sleep_ms(100)
            
            print('Disconnected')
        except asyncio.CancelledError:
            raise
        except Exception as e:
            print(f"Connection error: {e}")
        finally:
            connected = False
            connection = None
            await asyncio.sleep_ms(100)


async def blink_task():
    """Blink LED to show status"""
    while True:
        led.toggle()
        # Fast blink = advertising, slow blink = connected
        delay = 1000 if connected else 250
        await asyncio.sleep_ms(delay)


async def main():
    print("=" * 40)
    print("  BLE Mouse Remote")
    print("=" * 40)
    print("Button mapping:")
    for gpio, pad, name in BUTTONS:
        print(f"  GPIO {gpio}: {name}")
    print("=" * 40)
    
    tasks = [
        asyncio.create_task(peripheral_task()),
        asyncio.create_task(blink_task()),
        asyncio.create_task(button_task()),
    ]
    await asyncio.gather(*tasks)


# Run the main loop
asyncio.run(main())

