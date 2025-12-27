# Pico BLE Mouse Remote

A simple Bluetooth Low Energy (BLE) example using a Raspberry Pi Pico W to control your Windows PC mouse wirelessly!

## Overview

This project demonstrates how to:
- Send button presses over Bluetooth Low Energy from a Pico W
- Receive BLE notifications on Windows using Python
- Control mouse movement based on wireless input

## Hardware Requirements

- **Raspberry Pi Pico W** - The main microcontroller with built-in Bluetooth
- **6 Buttons** - Simple push buttons (momentary)

### Wiring

Connect each button between the GPIO pin and GND. No external resistors needed - internal pull-ups are used!

| GPIO | Function |
|------|----------|
| GP10 | Move Up |
| GP11 | Move Down |
| GP12 | Move Left |
| GP13 | Move Right |
| GP14 | Left Click |
| GP15 | Right Click |

### Wiring Diagram

```
                        ┌─────────────────────────────┐
                        │       Raspberry Pi          │
                        │         Pico W              │
                        │                             │
              ┌─────────┤ GP0                    VBUS ├─────────┐
              │         │ GP1                    VSYS │         │
              │         │ GND ─────────┬──────── GND ─┼─────────┼──┐
              │         │ GP2          │         3V3  │         │  │
              │         │ GP3          │              │         │  │
              │         │ GP4          │         GP28 │         │  │
              │         │ GP5          │         GND  │         │  │
              │         │ GND          │         GP27 │         │  │
              │         │ GP6          │         GP26 │         │  │
              │         │ GP7          │         RUN  │         │  │
              │         │ GP8          │         GP22 │         │  │
              │         │ GP9          │         GND  │         │  │
              │         │              │              │         │  │
     ┌────────┼─────────┤ GP10 (Up)    │         GP21 │         │  │
     │  ┌─────┼─────────┤ GP11 (Down)  │         GP20 │         │  │
     │  │  ┌──┼─────────┤ GP12 (Left)  │         GP19 │         │  │
     │  │  │ ┌┼─────────┤ GP13 (Right) │         GP18 │         │  │
     │  │  │ ││  ┌──────┤ GP14 (L-Clk) │         GP17 │         │  │
     │  │  │ ││  │  ┌───┤ GP15 (R-Clk) │         GP16 │         │  │
     │  │  │ ││  │  │   │ GND          │              │         │  │
     │  │  │ ││  │  │   └──────────────┴──────────────┘         │  │
     │  │  │ ││  │  │                                           │  │
     │  │  │ ││  │  │   ┌──────────────────────────────────────┘  │
     │  │  │ ││  │  │   │  All buttons share common GND           │
     │  │  │ ││  │  │   │                                         │
     ▼  ▼  ▼ ▼▼  ▼  ▼   ▼                                         │
    ┌─┐┌─┐┌─┐┌─┐┌─┐┌─┐                                            │
    │▓││▓││▓││▓││▓││▓│ ← Buttons (momentary push buttons)         │
    └┬┘└┬┘└┬┘└┬┘└┬┘└┬┘                                            │
     │  │  │  │  │  │                                             │
     └──┴──┴──┴──┴──┴─────────────────────────────────────────────┘
                        Common GND connection

```

## Software Requirements

### On the Pico W
- Latest MicroPython firmware from: https://micropython.org/download/RPI_PICO_W/
- Tested with **v1.27.0 (2025-12-09)**

The required libraries (`aioble`, `asyncio`) are included in the firmware.

### On Windows
- Python 3.8+ (Anaconda recommended)
- `bleak` - BLE library for Python
- `pyautogui` - Mouse/keyboard automation

#### Installing Anaconda (Recommended)

1. Download Anaconda from: https://www.anaconda.com/download
2. Run the installer and follow the prompts
3. Accept the default installation location (e.g., `C:\Users\<username>\anaconda3\`)
4. **Important:** You don't need to add Anaconda to PATH during installation

#### Installing Dependencies

Open **Anaconda Prompt** (search for it in the Start menu) and run:
```bash
pip install bleak pyautogui
```

Or if using regular Python:
```bash
pip install bleak pyautogui
```

## Files

| File | Description |
|------|-------------|
| `pico_button_ble.py` | Pico W code - single button to move mouse up via BLE |
| `windows_client.py` | Windows client - receives BLE data and controls mouse |
| `requirements.txt` | Python dependencies for Windows client |

## Quick Start

### Hardware
- Raspberry Pi Pico W
- 6 buttons connected between GPIO pins (10-15) and GND

### Run
1. Upload `pico_button_ble.py` to the Pico W
2. Run `windows_client.py` on your PC
3. Press direction buttons - mouse moves!
4. Hold direction buttons - mouse moves continuously
5. Press click buttons - mouse clicks!

## Setup

### 1. Flash the Pico W

1. Download the latest firmware (.uf2) from https://micropython.org/download/RPI_PICO_W/
2. Hold BOOTSEL button while plugging Pico W into USB
3. Drag the .uf2 file to the RPI-RP2 drive that appears
4. Upload `pico_button_ble.py` to the Pico W using Thonny or similar
5. Run it (or save as `main.py` for auto-start)

### 2. Run the Windows Client

#### Option A: Using Anaconda (Recommended)

1. Open **PowerShell** or **Command Prompt**
2. Navigate to the project folder:
   ```powershell
   cd C:\projects\pico_ble_remote
   ```
3. Run the client using Anaconda's Python:
   ```powershell
   C:\Users\<username>\anaconda3\python.exe windows_client.py
   ```
   Replace `<username>` with your Windows username.

#### Option B: Using Anaconda Prompt

1. Open **Anaconda Prompt** from the Start menu
2. Navigate to the project folder:
   ```bash
   cd C:\projects\pico_ble_remote
   ```
3. Run:
   ```bash
   python windows_client.py
   ```

#### Option C: If Python is in PATH

```powershell
cd C:\projects\pico_ble_remote
python windows_client.py
```

#### Expected Output

```
==================================================
  Mouse Remote - Windows BLE Client
==================================================

Scanning for 'mouseExample'...
Found device: mouseExample (XX:XX:XX:XX:XX:XX)
Connecting...
Connected: True
Subscribed! Waiting for touch pad presses...
```

## Button Mapping

| GPIO | Pad Index | Mouse Action |
|------|-----------|--------------|
| GP10 | 0 | Move Up (hold for continuous) |
| GP11 | 1 | Move Down (hold for continuous) |
| GP12 | 2 | Move Left (hold for continuous) |
| GP13 | 3 | Move Right (hold for continuous) |
| GP14 | 4 | Left Click |
| GP15 | 5 | Right Click |

### Adding More Buttons

The Windows client supports additional actions. Just add more buttons and send these pad indices:

| Pad Index | Mouse Action |
|-----------|--------------|
| 6 | Double Click |
| 7 | Scroll Up |
| 8 | Scroll Down |
| 9 | Diagonal Up-Left |
| 10 | Diagonal Up-Right |
| 11 | Middle Click |

## How It Works

### Bluetooth Communication

1. **Pico W advertises** as "mouseExample" with a custom BLE service
2. **Windows client scans** for the device using `bleak`
3. **Connection established** - no Windows pairing needed!
4. **Notifications sent** when button is pressed/released
5. **Mouse actions triggered** based on button press

### Custom BLE UUIDs

```
Service:        A5A5A5A5-FACE-1234-5678-00805F9B34FB
Characteristic: A5A5A5A5-FACE-1234-5678-00805F9B34FC
```

### Data Protocol

- Touch press: Single byte `0-11` (pad index)
- Touch release: Single byte `255`

## Configuration

### Mouse Speed

Edit `MOUSE_SPEED` in `windows_client.py`:
```python
MOUSE_SPEED = 20  # pixels per update (higher = faster)
```

### Custom Mappings

Modify the `handle_touch()` function in `windows_client.py` to change what each pad does.

## Troubleshooting

### "Device not found"
- Make sure Pico is powered and running `pico_button_ble.py`
- LED should be blinking fast (advertising mode)
- Cancel any pending Windows Bluetooth pairing dialogs

### "Connection failed"
- BLE connections can be flaky - try again
- Make sure no other device is connected to the Pico
- Restart the Pico and try again

### Mouse moves to corner and stops
- This is a safety feature (fail-safe)
- The movement will stop gracefully
- Release and touch again to continue

### Windows Bluetooth pairing never completes
- **Don't use Windows Bluetooth settings!**
- The Windows client connects directly via BLE
- Cancel any "Connecting..." dialogs in Windows

## LED Behavior

| LED Pattern | Meaning |
|-------------|---------|
| Fast blink (250ms) | Advertising - waiting for connection |
| Slow blink (1000ms) | Connected to Windows client |

## License

MIT License - Feel free to use and modify!

