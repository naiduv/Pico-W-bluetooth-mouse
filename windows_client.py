# Windows BLE Client for Mouse Remote Example
# Connects directly via BLE without requiring Windows Bluetooth pairing
# Controls mouse based on touch pad input

import asyncio
import sys

try:
    from bleak import BleakClient, BleakScanner
except ImportError:
    print("Error: bleak library not installed.")
    print("Install it with: pip install bleak")
    sys.exit(1)

try:
    import pyautogui
    # Disable fail-safe (moving mouse to corner won't stop the program)
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0  # No delay between actions
    MOUSE_ENABLED = True
except ImportError:
    print("Warning: pyautogui not installed. Mouse control disabled.")
    print("Install it with: pip install pyautogui")
    MOUSE_ENABLED = False

# UUIDs must match the Pico's remote_piano2.py
DEVICE_NAME = "mouseExample"
REMOTE_SERVICE_UUID = "A5A5A5A5-FACE-1234-5678-00805F9B34FB"
BUTTON_CHAR_UUID = "A5A5A5A5-FACE-1234-5678-00805F9B34FC"

# Note names for display
NOTE_NAMES = ["A3", "B3", "C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5", "D5", "E5"]

# Mouse movement speed (pixels per action)
MOUSE_SPEED = 20

# Mouse action mapping for each touch pad
# Pad 0 (A3): Move Up
# Pad 1 (B3): Move Down  
# Pad 2 (C4): Move Left
# Pad 3 (D4): Move Right
# Pad 4 (E4): Left Click
# Pad 5 (F4): Right Click
# Pad 6 (G4): Double Click
# Pad 7 (A4): Scroll Up
# Pad 8 (B4): Scroll Down
# Pad 9 (C5): Move Up-Left (diagonal)
# Pad 10 (D5): Move Up-Right (diagonal)
# Pad 11 (E5): Middle Click

# Track if a movement key is being held
active_movement = None
movement_task = None


async def continuous_movement():
    """Move mouse continuously while a direction pad is held"""
    global active_movement
    while active_movement is not None:
        if MOUSE_ENABLED:
            try:
                if active_movement == 0:  # Up
                    pyautogui.move(0, -MOUSE_SPEED)
                elif active_movement == 1:  # Down
                    pyautogui.move(0, MOUSE_SPEED)
                elif active_movement == 2:  # Left
                    pyautogui.move(-MOUSE_SPEED, 0)
                elif active_movement == 3:  # Right
                    pyautogui.move(MOUSE_SPEED, 0)
                elif active_movement == 9:  # Up-Left
                    pyautogui.move(-MOUSE_SPEED, -MOUSE_SPEED)
                elif active_movement == 10:  # Up-Right
                    pyautogui.move(MOUSE_SPEED, -MOUSE_SPEED)
            except pyautogui.FailSafeException:
                # Mouse hit screen corner - stop movement gracefully
                print("⚠️  Mouse reached screen edge - stopping movement")
                active_movement = None
                break
        await asyncio.sleep(0.02)  # 50 updates per second for smooth movement


def handle_touch(touch_index):
    """Handle a touch pad press - perform mouse action"""
    global active_movement, movement_task
    
    if not MOUSE_ENABLED:
        return
    
    # Movement actions (continuous while held)
    if touch_index in [0, 1, 2, 3, 9, 10]:
        active_movement = touch_index
        # Start continuous movement task
        asyncio.get_event_loop().create_task(continuous_movement())
    
    # Click actions (single action)
    elif touch_index == 4:  # Left Click
        pyautogui.click()
        print("   → Left Click")
    elif touch_index == 5:  # Right Click
        pyautogui.rightClick()
        print("   → Right Click")
    elif touch_index == 6:  # Double Click
        pyautogui.doubleClick()
        print("   → Double Click")
    elif touch_index == 7:  # Scroll Up
        pyautogui.scroll(3)
        print("   → Scroll Up")
    elif touch_index == 8:  # Scroll Down
        pyautogui.scroll(-3)
        print("   → Scroll Down")
    elif touch_index == 11:  # Middle Click
        pyautogui.middleClick()
        print("   → Middle Click")


def handle_release():
    """Handle touch pad release - stop continuous actions"""
    global active_movement
    active_movement = None


def notification_handler(sender, data: bytearray):
    """Handle incoming notifications from the Pico"""
    if len(data) > 0:
        touch_index = data[0]
        
        if touch_index == 255:  # Release event
            print("🔴 Released")
            handle_release()
        elif touch_index < len(NOTE_NAMES):
            print(f"🎹 Touch pad {touch_index} pressed - Note: {NOTE_NAMES[touch_index]}")
            handle_touch(touch_index)
        else:
            print(f"🎹 Touch pad {touch_index} pressed")
            handle_touch(touch_index)


async def scan_for_device():
    """Scan for the KevsRobots device"""
    print(f"Scanning for '{DEVICE_NAME}'...")
    
    device = await BleakScanner.find_device_by_name(DEVICE_NAME, timeout=10.0)
    
    if device is None:
        # Try scanning all devices and look for partial match
        print(f"Device '{DEVICE_NAME}' not found by name, scanning all devices...")
        devices = await BleakScanner.discover(timeout=10.0)
        
        print("\nFound BLE devices:")
        for d in devices:
            print(f"  - {d.name or 'Unknown'}: {d.address}")
            if d.name and DEVICE_NAME.lower() in d.name.lower():
                device = d
                break
    
    return device


async def connect_and_listen():
    """Main function to connect and listen for button presses"""
    
    device = await scan_for_device()
    
    if device is None:
        print(f"\nError: Could not find device '{DEVICE_NAME}'")
        print("Make sure:")
        print("  1. The Pico W is powered on and running remote_piano2.py")
        print("  2. The Pico W is advertising (LED should be blinking fast)")
        print("  3. No other device is connected to it")
        return
    
    print(f"\nFound device: {device.name} ({device.address})")
    print("Connecting...")
    
    try:
        async with BleakClient(device, timeout=20.0) as client:
            print(f"Connected: {client.is_connected}")
            
            # List services for debugging
            print("\nDiscovered services:")
            for service in client.services:
                print(f"  Service: {service.uuid}")
                for char in service.characteristics:
                    print(f"    Characteristic: {char.uuid}")
                    print(f"      Properties: {char.properties}")
            
            # Check if our service exists
            try:
                # Subscribe to notifications
                print(f"\nSubscribing to button notifications...")
                await client.start_notify(BUTTON_CHAR_UUID, notification_handler)
                print("Subscribed! Waiting for touch pad presses...")
                print("Press Ctrl+C to exit\n")
                print("-" * 40)
                
                # Keep the connection alive
                while client.is_connected:
                    await asyncio.sleep(0.1)
                    
            except Exception as e:
                print(f"Error subscribing to notifications: {e}")
                print("\nAvailable characteristics with notify property:")
                for service in client.services:
                    for char in service.characteristics:
                        if "notify" in char.properties:
                            print(f"  {char.uuid}")
                
    except asyncio.CancelledError:
        print("\nDisconnecting...")
    except Exception as e:
        print(f"\nConnection error: {e}")
        print("Try again - BLE connections can sometimes fail on first attempt")


async def main():
    print("=" * 50)
    print("  Mouse Remote - Windows BLE Client")
    print("=" * 50)
    print()
    
    try:
        await connect_and_listen()
    except KeyboardInterrupt:
        print("\nExiting...")


if __name__ == "__main__":
    asyncio.run(main())

