# Complete Setup Guide - Radio Transcription System

Step-by-step guide to set up your radio transcription and display system.

## Overview

This system captures radio transmissions, transcribes them, and displays them on an LED matrix:

```
SDR → trunk-recorder → audio files → Whisper transcription → API server → Matrix Portal display
```

---

## Part 1: Hardware Setup

### What You Need

1. **For Recording & Transcription**:
   - PC with RTX 3060 OR Jetson Orin Nano
   - SDR Radio (RTL-SDR recommended, ~$30)
   - USB cable for SDR

2. **For Display**:
   - Adafruit Matrix Portal M4 (~$25)
   - 64x32 RGB LED Matrix Panel (~$30)
   - 5V 4A Power Supply (~$15)

### Total Cost
- **Budget**: ~$100 (RTL-SDR + Matrix Portal + LED panel)
- **With Jetson**: ~$400 (add Jetson Orin Nano 8GB)

---

## Part 2: Software Installation

### Step 1: Install trunk-recorder

#### On Windows (with WSL2)

```bash
# Open WSL2 Ubuntu terminal
wsl

# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y \
    build-essential cmake git \
    libboost-all-dev libcurl4-openssl-dev \
    libgmp-dev libhackrf-dev libpthread-stubs0-dev \
    libssl-dev libuhd-dev libusb-1.0-0-dev \
    gnuradio-dev gr-osmosdr libsndfile1-dev \
    libsoapysdr-dev sox

# Clone trunk-recorder
cd ~
git clone https://github.com/robotastic/trunk-recorder.git
cd trunk-recorder

# Build
mkdir build && cd build
cmake ..
make -j$(nproc)
sudo make install
```

#### On Linux/Jetson

Same commands as above (without the `wsl` step).

#### On macOS

```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install gnuradio gr-osmosdr librtlsdr hackrf airspy soapysdr

# Clone and build
git clone https://github.com/robotastic/trunk-recorder.git
cd trunk-recorder
mkdir build && cd build
cmake ..
make -j$(sysctl -n hw.ncpu)
sudo make install
```

### Step 2: Configure trunk-recorder

Create `/path/to/radio/trunk-recorder/config.json`:

```json
{
  "sources": [{
    "center": 854000000,
    "rate": 2048000,
    "driver": "rtlsdr",
    "device": "0"
  }],
  "systems": [{
    "control_channels": [854462500],
    "type": "p25",
    "talkgroupsFile": "talkgroups.csv",
    "shortName": "myradio",
    "audioArchive": true,
    "callLog": true
  }],
  "callTimeout": 3,
  "logLevel": "info",
  "captureDir": "./recordings"
}
```

**Important**: Replace frequencies with your local system:
- Visit [RadioReference.com](https://www.radioreference.com)
- Search your county/city
- Find P25 trunked system
- Note control channels and center frequency

### Step 3: Test SDR Hardware

```bash
# Test RTL-SDR connection
rtl_test

# You should see:
# Found 1 device(s):
#   0:  Realtek, RTL2838UHIDIR, SN: 00000001

# Press Ctrl+C to stop
```

If device not found:
```bash
# Check USB connection
lsusb | grep RTL

# Install drivers if needed
sudo apt-get install rtl-sdr
```

### Step 4: Install Python Transcription Service

```bash
cd /path/to/radio/transcription-service

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### For NVIDIA GPU (RTX 3060)

```bash
# Verify CUDA is available
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# If False, install CUDA-enabled PyTorch:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

#### For Jetson

```bash
# PyTorch comes with JetPack
# Install specific version for Jetson:
pip3 install torch torchvision torchaudio --extra-index-url https://developer.download.nvidia.com/compute/redist/jp/v511
```

### Step 5: Set Up Matrix Portal M4

See [matrix-portal/README.md](matrix-portal/README.md) for detailed instructions.

**Quick steps:**
1. Install CircuitPython 9.x on Matrix Portal M4
2. Copy required libraries to `lib/`
3. Copy `code.py` to `CIRCUITPY` drive
4. Create `secrets.py` with WiFi credentials
5. Connect LED matrix to Matrix Portal

---

## Part 3: Configuration

### Find Your Network IP Address

The Matrix Portal needs to know where to find the API server.

**On Windows:**
```cmd
ipconfig
# Look for "IPv4 Address" under your active network adapter
# Example: 192.168.1.100
```

**On Linux/Mac:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
# Or
ip addr show
```

**On Jetson:**
```bash
hostname -I
```

### Configure Matrix Portal

Edit `secrets.py` on the `CIRCUITPY` drive:

```python
secrets = {
    "ssid": "YourWiFiNetwork",
    "password": "YourWiFiPassword",
    "api_host": "192.168.1.100",  # Use the IP from above
    "api_port": 5000,
}
```

---

## Part 4: Running the System

### Terminal 1: Start trunk-recorder

```bash
cd /path/to/radio/trunk-recorder
mkdir -p recordings

# Run trunk-recorder
./trunk-recorder --config=config.json
```

**Expected output:**
```
[INFO] Starting trunk-recorder
[INFO] Source 0: RTL-SDR connected
[INFO] System myradio: Monitoring control channel 854.4625 MHz
[INFO] Waiting for calls...
```

### Terminal 2: Start Transcription Service

```bash
cd /path/to/radio/transcription-service
source venv/bin/activate  # If using virtualenv

# Run with base model (recommended to start)
python transcriber.py --model base --watch-dir ../trunk-recorder/recordings
```

**Expected output:**
```
======================================================================
Radio Transcription Service
======================================================================
Watch Directory: /path/to/radio/trunk-recorder/recordings
Whisper Model: base
Device: cuda
======================================================================
[Whisper] Loading base model on cuda...
[Whisper] Model loaded successfully
[Watcher] Monitoring recordings for new audio files...
[Watcher] Press Ctrl+C to stop
[API] Starting server on http://0.0.0.0:5000
```

### Terminal 3: Monitor API (Optional)

```bash
# Test API is working
curl http://localhost:5000/health

# Watch for new transcriptions
watch -n 2 'curl -s http://localhost:5000/transcriptions/latest | python -m json.tool'
```

### Matrix Portal

- Should display "RADIO" / "MONITOR" / "ONLINE"
- Wait for radio activity
- Transcriptions will scroll across the display

---

## Part 5: Testing

### Test Without Real Radio

Create a test audio file to verify the transcription pipeline:

```bash
# Create recordings directory if it doesn't exist
mkdir -p trunk-recorder/recordings

# Generate a test audio file with speech
# Option 1: Use text-to-speech (Mac)
say "Unit ten responding to scene" -o test.wav

# Option 2: Use text-to-speech (Linux)
espeak "Unit ten responding to scene" -w test.wav

# Option 3: Record yourself saying something
# Use Audacity or any audio recorder, export as WAV

# Copy to recordings with correct naming format
# Format: {timestamp}-{talkgroup}-{duration}.wav
cp test.wav trunk-recorder/recordings/$(date +%s)-12345-5.0.wav
```

**Watch the transcription service terminal** - you should see:
```
[Handler] Processing: .../1234567890-12345-5.0.wav
[Handler] Transcribing talkgroup 12345...
[Handler] ✓ Transcribed: "Unit ten responding to scene"
```

**Check API:**
```bash
curl http://localhost:5000/transcriptions/latest
```

**Matrix Portal** should display:
```
TG12345: Unit ten responding to scene
```

---

## Part 6: Troubleshooting

### trunk-recorder Issues

#### No Audio Recorded

**Problem**: trunk-recorder runs but no files in recordings/

**Solutions**:
1. Verify control channel frequency is correct
2. Check if talkgroups are active (use RadioReference)
3. Increase log level:
   ```json
   "logLevel": "debug"
   ```
4. Try a different control channel from the list

#### SDR Not Detected

```bash
# Check if device is visible
rtl_test

# If not found, try:
sudo apt-get install --reinstall rtl-sdr librtlsdr-dev

# Unplug and replug USB device
```

### Transcription Service Issues

#### CUDA Out of Memory

**Problem**: `RuntimeError: CUDA out of memory`

**Solution**:
```bash
# Use smaller model
python transcriber.py --model tiny

# Or force CPU
python transcriber.py --device cpu
```

#### Slow Transcription

**Problem**: Taking 10+ seconds per file

**Solutions**:
- Verify GPU is being used: Check log says "cuda" not "cpu"
- Close other GPU applications
- Use smaller model: `--model tiny`

#### No Speech Detected

**Problem**: Empty transcriptions

**Solutions**:
- Check audio file plays correctly
- Ensure audio has actual speech (not just static)
- Try larger model: `--model small` or `--model medium`
- Verify audio format is supported (WAV, 16-bit recommended)

### Matrix Portal Issues

#### WiFi Connection Failed

**Problem**: "WiFi FAIL" on display

**Solutions**:
- Matrix Portal only supports 2.4GHz WiFi (not 5GHz)
- Check SSID and password in secrets.py
- Move closer to router
- Check serial console for detailed error

#### No Transcriptions Displayed

**Problem**: "No transcriptions available"

**Solutions**:
```bash
# Test API from another computer on same network
curl http://192.168.1.100:5000/health

# If this fails:
# 1. Check firewall on PC/Jetson
sudo ufw allow 5000  # Linux
# Windows: Add inbound rule for port 5000

# 2. Verify API is listening on all interfaces (0.0.0.0)
netstat -tlnp | grep 5000

# 3. Check correct IP in Matrix Portal secrets.py
```

### General Tips

1. **Check all services are running**:
   - trunk-recorder
   - transcription service
   - API server (part of transcription service)

2. **Use serial console** to see Matrix Portal errors:
   ```bash
   screen /dev/ttyACM0 115200
   ```

3. **Test each component separately**:
   - trunk-recorder → Check recordings directory
   - Transcription → Drop test file, check API
   - Matrix Portal → Check WiFi, check API endpoint

---

## Part 7: Advanced Configuration

### Use Different Whisper Model

```bash
# Tiny (fastest, least accurate)
python transcriber.py --model tiny

# Base (recommended, good balance)
python transcriber.py --model base

# Small (better accuracy, slower)
python transcriber.py --model small

# Medium (best accuracy, requires more VRAM)
python transcriber.py --model medium
```

### Customize Matrix Display

Edit `matrix-portal/code.py`:

```python
# Change poll rate (seconds)
POLL_INTERVAL = 5

# Change scroll speed
SCROLL_SPEED = 0.03  # Lower = slower

# Change color
TEXT_COLOR = 0x00FF00  # Green

# Color by talkgroup
TALKGROUP_COLORS = {
    "12345": 0xFF0000,  # Red
    "67890": 0x00FF00,  # Green
}
```

### Filter Specific Talkgroups

Edit `trunk-recorder/config.json`:

```json
"systems": [{
  ...
  "talkgroups": [12345, 67890, 11111],  # Only record these
  ...
}]
```

Or filter in transcription service by editing `api_server.py`.

---

## Part 8: Running as a Service (24/7 Operation)

### Linux/Jetson Systemd Service

Create `/etc/systemd/system/radio-transcription.service`:

```ini
[Unit]
Description=Radio Transcription Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/radio/transcription-service
ExecStart=/path/to/radio/transcription-service/venv/bin/python transcriber.py --model base
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable radio-transcription
sudo systemctl start radio-transcription
sudo systemctl status radio-transcription
```

### View Logs

```bash
sudo journalctl -u radio-transcription -f
```

---

## Part 9: Next Steps

### Enhancements

1. **Database Storage**: Replace in-memory database with SQLite/PostgreSQL
2. **Web Dashboard**: Create web UI to view transcriptions
3. **Audio Playback**: Store and serve original audio files
4. **Alerts**: Send notifications for specific keywords
5. **Multi-Matrix Support**: Display on multiple LED matrices
6. **Speaker Identification**: Track and identify regular speakers
7. **Recording Archive**: Save transcriptions to disk

### Resources

- [trunk-recorder Wiki](https://github.com/TrunkRecorder/trunk-recorder/wiki)
- [RadioReference](https://www.radioreference.com) - Find local frequencies
- [Whisper Documentation](https://github.com/openai/whisper)
- [Matrix Portal Guide](https://learn.adafruit.com/adafruit-matrixportal-m4)

---

## Support

If you encounter issues:

1. Check logs from all three components
2. Verify network connectivity between components
3. Test each component independently
4. Check hardware connections
5. Review configuration files

For trunk-recorder issues: https://github.com/TrunkRecorder/trunk-recorder/issues
