# Matrix Portal M4 - Radio Transcription Display

CircuitPython code for displaying real-time radio transcriptions on an Adafruit Matrix Portal M4 with RGB LED matrix.

## Hardware Requirements

- **Adafruit Matrix Portal M4** ([Product Link](https://www.adafruit.com/product/4745))
- **64x32 RGB LED Matrix Panel** (HUB75 interface)
- **USB-C cable** for power and programming
- **5V 4A power supply** for the LED matrix

## Software Requirements

- **CircuitPython 9.x** for Matrix Portal M4
- Required CircuitPython libraries (included in bundle)

## Installation

### 1. Install CircuitPython

1. Download the latest CircuitPython for Matrix Portal M4:
   - Visit: https://circuitpython.org/board/matrix_portal_m4/
   - Download the `.uf2` file

2. Enter bootloader mode:
   - Plug Matrix Portal into your computer via USB
   - Double-click the reset button
   - A `MATRIXBOOT` drive should appear

3. Copy the `.uf2` file to the `MATRIXBOOT` drive
   - The device will reboot automatically
   - A `CIRCUITPY` drive should now appear

### 2. Install Required Libraries

Download the CircuitPython Library Bundle:
- Visit: https://circuitpython.org/libraries
- Download the bundle matching your CircuitPython version (9.x)
- Extract the bundle

Copy these libraries to `CIRCUITPY/lib/`:
```
adafruit_requests.mpy
adafruit_display_text/
adafruit_bitmap_font/
```

### 3. Copy Project Files

Copy these files to the `CIRCUITPY` drive:

```
CIRCUITPY/
├── code.py                  # Main application code
├── secrets.py              # WiFi credentials (create from example)
└── fonts/                  # Optional: custom fonts
    └── 5x8.bdf
```

**Create secrets.py:**
```bash
cp secrets.py.example secrets.py
# Edit secrets.py with your WiFi credentials and API server IP
```

### 4. Configure Your Settings

Edit `secrets.py` on the `CIRCUITPY` drive:

```python
secrets = {
    "ssid": "YourWiFiNetwork",
    "password": "YourWiFiPassword",
    "api_host": "192.168.1.100",  # IP of PC/Jetson running API
    "api_port": 5000,
}
```

**Finding your API server IP:**

On your PC/Jetson running the transcription service:
```bash
# Linux/Mac
ifconfig | grep "inet "

# Windows
ipconfig
```

## Configuration Options

Edit `code.py` to customize:

```python
# Polling interval (how often to check for new transcriptions)
POLL_INTERVAL = 3  # seconds

# Scroll speed (lower = slower)
SCROLL_SPEED = 0.05  # seconds per pixel

# Text color (RGB hex)
TEXT_COLOR = 0xFF0000  # Red
# Other colors:
# 0x00FF00  # Green
# 0x0000FF  # Blue
# 0xFFFF00  # Yellow
# 0xFF00FF  # Magenta
# 0x00FFFF  # Cyan
# 0xFFFFFF  # White

# Text size
TEXT_SCALE = 1  # 1 or 2
```

## Usage

1. Connect the RGB LED matrix to the Matrix Portal M4
2. Power the Matrix Portal via USB-C
3. Power the LED matrix with 5V power supply
4. The display will show:
   - "RADIO" / "MONITOR" on startup
   - "ONLINE" when connected to WiFi
   - Scrolling transcriptions as they arrive

### Display Format

```
TG12345: Unit 10 responding to scene
```
- `TG12345` = Talkgroup ID
- Followed by the transcribed text

## Troubleshooting

### WiFi Connection Failed

**Problem**: "WiFi FAIL" displayed

**Solutions**:
- Verify SSID and password in `secrets.py`
- Check 2.4GHz WiFi (Matrix Portal doesn't support 5GHz)
- Move closer to WiFi router
- Check serial console for error details:
  ```bash
  # Install screen or another serial monitor
  screen /dev/ttyACM0 115200  # Linux/Mac
  # Or use Mu Editor or Thonny
  ```

### No Transcriptions Showing

**Problem**: Display shows "No transcriptions available"

**Solutions**:
- Verify API server is running: `curl http://YOUR_IP:5000/health`
- Check firewall settings on PC/Jetson (allow port 5000)
- Verify `api_host` IP address in `secrets.py`
- Check that trunk-recorder is recording and transcriber is running

### Display is Blank

**Problem**: Matrix stays dark

**Solutions**:
- Check LED matrix power supply (5V 4A minimum)
- Verify matrix cable is fully seated in Matrix Portal
- Check serial console for errors
- Try the Matrix Portal test code from Adafruit

### Text is Garbled or Corrupted

**Problem**: Characters don't display correctly

**Solutions**:
- Ensure CircuitPython libraries are correct version
- Reinstall `adafruit_display_text` library
- Try reducing `TEXT_SCALE` to 1

### "Out of Memory" Errors

**Problem**: Device resets or shows memory errors

**Solutions**:
- Reduce `POLL_INTERVAL` (less frequent requests)
- Remove unused libraries from `/lib`
- Clear unnecessary files from CIRCUITPY drive

## Viewing Serial Output

To see debug output and errors:

### Using Screen (Linux/Mac)
```bash
screen /dev/ttyACM0 115200
# Press Ctrl+A, then K to exit
```

### Using Mu Editor
1. Download Mu Editor: https://codewith.mu/
2. Open Mu Editor
3. Click "Serial" button
4. View output in bottom pane

### Using PuTTY (Windows)
1. Open Device Manager, find COM port
2. Open PuTTY
3. Select "Serial", enter COM port
4. Set speed to 115200

## Custom Fonts

To use custom bitmap fonts:

1. Create or download a `.bdf` font file (5x8 recommended for 64x32 display)
2. Copy to `CIRCUITPY/fonts/`
3. Code will automatically use it

**Recommended fonts:**
- 5x8.bdf (included in Adafruit's font pack)
- 6x10.bdf (slightly larger)

## Advanced: Color-Coding by Talkgroup

Edit `code.py` to add color-coding:

```python
# Define colors for specific talkgroups
TALKGROUP_COLORS = {
    "12345": 0xFF0000,  # Red for emergency
    "67890": 0x00FF00,  # Green for public works
}

# In the main loop, use:
color = TALKGROUP_COLORS.get(talkgroup, 0xFFFFFF)  # Default white
```

## Power Consumption

- Matrix Portal M4: ~200mA @ 5V
- 64x32 LED Matrix: 1-4A @ 5V (depending on brightness and content)
- **Total**: 4A power supply recommended

## Matrix Size Support

Code supports different matrix sizes. Edit in `code.py`:

```python
MATRIX_WIDTH = 64   # Change to 32, 64, 128, etc.
MATRIX_HEIGHT = 32  # Change to 16, 32, 64, etc.
```

Common sizes:
- 32x16
- 64x32 (default)
- 64x64
- 128x32

## Performance

- **API polling**: Every 3 seconds (configurable)
- **Scroll speed**: ~1 second per 20 characters
- **Latency**: 3-6 seconds from transmission to display

## Resources

- [Adafruit Matrix Portal Guide](https://learn.adafruit.com/adafruit-matrixportal-m4)
- [CircuitPython Documentation](https://docs.circuitpython.org/)
- [Matrix Portal Pinouts](https://learn.adafruit.com/adafruit-matrixportal-m4/pinouts)

## Safety Notes

⚠️ **LED Matrix Power**:
- Always use proper 5V power supply
- Don't power large matrices from USB alone
- Use appropriate gauge wire for power
- Follow polarity markings carefully
