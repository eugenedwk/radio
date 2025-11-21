# Trunk-Recorder Setup Guide

## Installation on Windows/Linux

### Prerequisites

- SDR Hardware (RTL-SDR, HackRF, etc.)
- Windows: WSL2 or native Windows build
- Linux: Ubuntu 20.04+ recommended

### Option 1: Docker (Recommended)

```bash
docker pull robotastic/trunk-recorder
```

### Option 2: Build from Source (Linux/WSL2)

```bash
# Install dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y \
    build-essential \
    cmake \
    git \
    libboost-all-dev \
    libcurl4-openssl-dev \
    libgmp-dev \
    libhackrf-dev \
    libpthread-stubs0-dev \
    libssl-dev \
    libuhd-dev \
    libusb-1.0-0-dev \
    gnuradio-dev \
    gr-osmosdr \
    libsndfile1-dev \
    libsoapysdr-dev \
    sox

# Clone and build
git clone https://github.com/robotastic/trunk-recorder.git
cd trunk-recorder
mkdir build
cd build
cmake ..
make
sudo make install
```

### Option 3: Windows Native

Download pre-built binaries from: https://github.com/TrunkRecorder/trunk-recorder/releases

## Configuration

Create a `config.json` file in this directory:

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
    "unitTagsFile": "unit_tags.csv",
    "apiKey": "YOUR_API_KEY_HERE",
    "shortName": "myradio",
    "uploadScript": "",
    "audioArchive": true,
    "callLog": true,
    "recordUnknown": true
  }],
  "callTimeout": 3,
  "logLevel": "info",
  "captureDir": "./recordings",
  "uploadServer": "",
  "controlWarnRate": 10,
  "controlRetuneLimit": 0
}
```

## Important Configuration Parameters

- **center**: Center frequency of your SDR (in Hz)
- **rate**: Sample rate (typically 2048000)
- **control_channels**: Array of control channel frequencies for your trunked system
- **type**: Radio system type ("p25", "smartnet", etc.)
- **captureDir**: Directory where audio files will be saved (default: ./recordings)

## Finding Your Local Radio Frequencies

1. Visit [RadioReference.com](https://www.radioreference.com/)
2. Search for your local area
3. Find P25 or SmartNet trunked systems
4. Note the control channel frequencies and talkgroup IDs

## Running Trunk-Recorder

```bash
# Make sure your SDR is connected
./trunk-recorder --config=config.json

# Or with Docker
docker run -it --privileged -v ${PWD}:/app robotastic/trunk-recorder /app/config.json
```

## Output Files

Trunk-recorder will create audio files in the `captureDir` directory with naming format:
```
{timestamp}-{talkgroup_id}-{call_duration}.wav
```

The transcription service will monitor this directory for new files.

## Troubleshooting

### SDR Not Detected
```bash
# Test RTL-SDR
rtl_test

# List devices
rtl_test -l
```

### No Audio Recorded
- Verify control channel frequencies are correct
- Check that your SDR supports the frequency range
- Ensure talkgroups are active in your area
- Increase `logLevel` to "debug" in config.json

### Resources

- [Official Documentation](https://github.com/TrunkRecorder/trunk-recorder)
- [RadioReference](https://www.radioreference.com/) - Find local frequencies
- [Trunk-Recorder Wiki](https://github.com/TrunkRecorder/trunk-recorder/wiki)
