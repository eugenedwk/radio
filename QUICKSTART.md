# Quick Start Guide

Get your radio transcription system up and running in 30 minutes.

## Prerequisites

- RTX 3060 PC (or similar with CUDA GPU)
- RTL-SDR or compatible radio
- Adafruit Matrix Portal M4 + 64x32 LED matrix
- Python 3.8+

---

## Step 1: Install Dependencies (5 min)

### Python Environment

```bash
cd transcription-service
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Verify GPU

```bash
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
# Should print: CUDA: True
```

---

## Step 2: Install trunk-recorder (10-15 min)

**Linux/WSL2:**
```bash
sudo apt-get update
sudo apt-get install -y gnuradio-dev gr-osmosdr libuhd-dev build-essential cmake git
git clone https://github.com/robotastic/trunk-recorder.git ~/trunk-recorder
cd ~/trunk-recorder
mkdir build && cd build
cmake .. && make -j$(nproc) && sudo make install
```

**macOS:**
```bash
brew install gnuradio gr-osmosdr
git clone https://github.com/robotastic/trunk-recorder.git ~/trunk-recorder
cd ~/trunk-recorder
mkdir build && cd build
cmake .. && make && sudo make install
```

---

## Step 3: Configure trunk-recorder (5 min)

### Find Your Local Radio System

1. Go to [RadioReference.com](https://www.radioreference.com)
2. Search for your county/city
3. Find a P25 trunked system
4. Note the control channel frequencies

### Create Configuration

```bash
cd trunk-recorder
cp ../config.json.example config.json
```

Edit `config.json` with your frequencies:
```json
{
  "sources": [{
    "center": 854000000,        // Your center frequency
    "rate": 2048000,
    "driver": "rtlsdr"
  }],
  "systems": [{
    "control_channels": [854462500],  // Your control channel
    "type": "p25",
    "shortName": "myradio",
    "captureDir": "./recordings"
  }],
  "callTimeout": 3,
  "logLevel": "info",
  "captureDir": "./recordings"
}
```

---

## Step 4: Set Up Matrix Portal (5 min)

### Install CircuitPython

1. Download CircuitPython for Matrix Portal M4: https://circuitpython.org/board/matrix_portal_m4/
2. Double-click reset button on Matrix Portal
3. Drag `.uf2` file to `MATRIXBOOT` drive

### Install Libraries

Download bundle: https://circuitpython.org/libraries

Copy to `CIRCUITPY/lib/`:
- `adafruit_requests.mpy`
- `adafruit_display_text/`
- `adafruit_bitmap_font/`

### Configure WiFi

Create `CIRCUITPY/secrets.py`:
```python
secrets = {
    "ssid": "YourWiFi",
    "password": "YourPassword",
    "api_host": "192.168.1.100",  # Your PC IP
    "api_port": 5000,
}
```

Copy `matrix-portal/code.py` to `CIRCUITPY/code.py`

---

## Step 5: Run Everything (2 min)

### Terminal 1: trunk-recorder
```bash
cd trunk-recorder
mkdir -p recordings
./trunk-recorder --config=config.json
```

### Terminal 2: Transcription Service
```bash
cd transcription-service
source venv/bin/activate
python transcriber.py --model base
```

### Matrix Portal
- Will auto-start when powered
- Should show "RADIO" → "ONLINE"
- Wait for radio traffic!

---

## Step 6: Test It

Create a test audio file:

```bash
# Mac
say "Unit ten responding" -o test.wav

# Linux
espeak "Unit ten responding" -w test.wav

# Copy to recordings
cp test.wav trunk-recorder/recordings/$(date +%s)-12345-3.0.wav
```

Watch for:
1. **Transcription service**: Shows "✓ Transcribed: Unit ten responding"
2. **API test**: `curl http://localhost:5000/transcriptions/latest`
3. **Matrix Portal**: Scrolls "TG12345: Unit ten responding"

---

## Troubleshooting

### GPU Not Working
```bash
# Reinstall PyTorch with CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Matrix Portal Can't Connect
- Check 2.4GHz WiFi (not 5GHz)
- Verify PC IP: `ipconfig` (Windows) or `ifconfig` (Mac/Linux)
- Test API: `curl http://YOUR_IP:5000/health`

### trunk-recorder No Audio
- Verify SDR: `rtl_test`
- Check control channel is correct
- Set `"logLevel": "debug"` in config.json

### Still Having Issues?
See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed troubleshooting.

---

## What's Next?

- **Adjust Whisper model**: Try `--model small` or `--model medium` for better accuracy
- **Filter talkgroups**: Edit config.json to record specific talkgroups only
- **Customize display**: Change colors and scroll speed in Matrix Portal code.py
- **Run 24/7**: Set up systemd service (see SETUP_GUIDE.md)

## Need Help?

1. Check logs from all three components
2. Review [SETUP_GUIDE.md](SETUP_GUIDE.md)
3. See [HARDWARE_OPTIONS.md](HARDWARE_OPTIONS.md) for alternative hardware
4. trunk-recorder issues: https://github.com/TrunkRecorder/trunk-recorder/issues
