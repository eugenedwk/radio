# Hardware Options for Radio Transcription System

This document compares various hardware platforms suitable for running trunk-recorder and Whisper transcription.

## System Requirements

- **SDR Support**: USB ports for RTL-SDR or similar
- **Whisper Transcription**: GPU/accelerator for real-time performance
- **Always-On**: Low power consumption preferred for 24/7 operation
- **Network**: WiFi or Ethernet for API server

---

## NVIDIA Jetson Family (Recommended)

| Device | CUDA Cores | RAM | Power | Price | Best For |
|--------|------------|-----|-------|-------|----------|
| **Jetson Orin Nano 4GB** | 512 | 4GB | 5-10W | ~$199 | Budget option, base model |
| **Jetson Orin Nano 8GB** | 1024 | 8GB | 7-15W | ~$299 | **Sweet spot for this app** ⭐ |
| **Jetson Orin NX 8GB** | 1024 | 8GB | 10-25W | ~$399 | More I/O options |
| **Jetson Orin NX 16GB** | 1024 | 16GB | 10-25W | ~$499 | Overkill but future-proof |
| **Jetson Xavier NX** | 384 | 8GB | 10-20W | ~$399 | Previous gen, still capable |

### Jetson Advantages
- ✅ Native CUDA support for Whisper
- ✅ Low power (5-15W) for 24/7 operation
- ✅ Designed for edge AI workloads
- ✅ Mature software ecosystem (JetPack SDK)
- ✅ ARM64 Linux (Ubuntu-based)
- ✅ Compact form factor

### Jetson Disadvantages
- ❌ Requires compilation of trunk-recorder for ARM64
- ❌ More expensive than Raspberry Pi
- ❌ Limited to NVIDIA ecosystem

### Whisper Performance on Jetson Orin Nano 8GB

| Whisper Model | Processing Time | VRAM Usage | Recommended |
|---------------|-----------------|------------|-------------|
| tiny          | ~0.5-1s         | ~500MB     | ✅ Yes      |
| base          | ~1-2s           | ~1GB       | ✅ Yes      |
| small         | ~2-4s           | ~2GB       | ✅ Yes      |
| medium        | ~5-10s          | ~5GB       | ⚠️ Possible |
| large         | Too slow        | ~10GB      | ❌ No       |

### Installation Notes
```bash
# JetPack includes CUDA toolkit and cuDNN
sudo apt-get update
sudo apt-get install python3-pip

# Install PyTorch for Jetson
pip3 install torch torchaudio --extra-index-url https://developer.download.nvidia.com/compute/redist/jp/v511

# Install Whisper
pip3 install openai-whisper

# Build trunk-recorder from source (ARM64)
# Follow standard Linux build instructions
```

---

## Desktop PC Options

### NVIDIA RTX 3060 (Your Current Setup)

| Spec | Value |
|------|-------|
| CUDA Cores | 3584 |
| VRAM | 12GB |
| Power | 170W (GPU only) + CPU/system |
| Price | ~$300-400 (if purchasing new) |

#### Whisper Performance
| Model | Processing Time |
|-------|-----------------|
| tiny  | ~0.2-0.5s |
| base  | ~0.5-1s |
| small | ~1-2s |
| medium | ~2-4s |
| large | ~4-8s |

#### Pros
- ✅ Best performance
- ✅ Can run any Whisper model
- ✅ x86/x64 compatibility (easy software)
- ✅ Already owned

#### Cons
- ❌ High power consumption (~200-300W total)
- ❌ Noisy (fans)
- ❌ Large footprint
- ❌ Not ideal for 24/7 operation
- ❌ **Annual power cost**: ~$150-200 @ $0.12/kWh

### AMD Ryzen AI Mini PCs

**Example**: Minisforum UM790 Pro, Beelink SER7

| Spec | Value |
|------|-------|
| GPU | Radeon 780M / 680M |
| RAM | 16-32GB |
| Power | 15-30W |
| Price | ~$400-600 |

#### Pros
- ✅ Low power for desktop performance
- ✅ x86/x64 compatibility
- ✅ Good integrated graphics (ROCm support)
- ✅ Compact form factor

#### Cons
- ❌ ROCm setup can be tricky
- ❌ Less optimized for AI vs NVIDIA
- ❌ More expensive than Jetson

---

## Intel-based Options

### Intel NUC with Arc GPU

**Example**: NUC 13 Extreme with Arc A750

| Spec | Value |
|------|-------|
| GPU | Arc A750 (28 Xe-cores) |
| RAM | 16-64GB |
| Power | 40-120W |
| Price | ~$500-800 |

#### Pros
- ✅ Strong GPU performance
- ✅ x86/x64 compatibility
- ✅ Upgradeable

#### Cons
- ❌ Higher power than Jetson
- ❌ Expensive
- ❌ Overkill for this application

### Intel Core Ultra (Meteor Lake) Mini PCs

**Example**: Intel NUC with Core Ultra 7 155H

| Spec | Value |
|------|-------|
| NPU | Intel AI Boost |
| iGPU | Arc Graphics |
| RAM | 16-32GB |
| Power | 15-28W |
| Price | ~$400-600 |

#### Pros
- ✅ Built-in NPU for AI tasks
- ✅ Low power consumption
- ✅ Modern platform

#### Cons
- ❌ NPU support for Whisper still immature
- ❌ Would primarily use iGPU (Arc)
- ❌ Newer platform, less documentation

---

## Raspberry Pi Options

### Raspberry Pi 5 (8GB)

| Spec | Value |
|------|-------|
| CPU | Quad-core ARM Cortex-A76 @ 2.4GHz |
| RAM | 8GB |
| GPU | VideoCore VII |
| Power | ~8-12W |
| Price | ~$80 |

#### Without Accelerator
- ❌ **Too slow** for Whisper (CPU-only would take 30-60s+ per file)
- ✅ Can run trunk-recorder fine
- ⚠️ Consider cloud API for transcription

#### With AI HAT
- Price: $80 + $70 = $150
- Performance: Limited vs Jetson
- ❌ Still slower than Jetson for Whisper

#### With Coral USB Accelerator
- Price: $80 + $60 = $140
- ❌ Coral TPU doesn't support Whisper models
- ❌ Not suitable for this project

### Raspberry Pi 5 + Cloud Transcription

**Best Budget Option**

```bash
# Run trunk-recorder on Pi
# Send audio to OpenAI Whisper API
# Cost: ~$0.006/minute transcribed
```

#### Pros
- ✅ Cheapest hardware ($80)
- ✅ Low power (8-12W)
- ✅ Simple setup
- ✅ Best transcription quality (large model)

#### Cons
- ❌ Ongoing API costs
- ❌ Requires internet connection
- ❌ Privacy concerns (audio sent to cloud)
- ❌ Latency (1-3s for API round-trip)

---

## Google Coral Dev Board

| Spec | Value |
|------|-------|
| TPU | Edge TPU coprocessor |
| CPU | NXP i.MX 8M SoC |
| RAM | 1GB |
| Price | ~$150 |

#### Verdict
- ❌ **Not compatible** with this project
- ❌ Edge TPU only runs TensorFlow Lite models
- ❌ Whisper models are PyTorch-based
- ❌ Would need custom model conversion (complex)

---

## Used/Refurbished Options

### Mini PC with GTX 1650
- **Price**: ~$300-400 used
- **Performance**: Good for Whisper (base/small/medium models)
- **Power**: ~50-75W

### Used Jetson Xavier NX
- **Price**: ~$200-250 used
- **Performance**: Similar to Orin Nano
- **Previous generation but still capable**

### Dell Optiplex with GTX 1060
- **Price**: ~$200-300 used
- **Performance**: Solid for Whisper
- **Power**: ~100-150W

---

## Power Consumption Comparison

Assuming 24/7 operation at $0.12/kWh:

| Device | Power Draw | Daily Cost | Monthly Cost | Annual Cost |
|--------|------------|------------|--------------|-------------|
| Jetson Orin Nano | 10W | $0.03 | $0.86 | $10.50 |
| Raspberry Pi 5 | 10W | $0.03 | $0.86 | $10.50 |
| AMD Mini PC | 25W | $0.07 | $2.16 | $26.28 |
| RTX 3060 PC | 250W | $0.72 | $21.60 | $262.80 |
| Intel NUC Arc | 80W | $0.23 | $6.91 | $84.10 |

**5-year total cost (hardware + power):**
- Jetson Orin Nano 8GB: $299 + $52 = **$351**
- RTX 3060 PC: $400 + $1,314 = **$1,714**

---

## Recommendations by Use Case

### 🏆 Best Overall: **Jetson Orin Nano 8GB** ($299)
- Perfect balance of performance, power, and price
- Designed exactly for edge AI applications
- Can run "base" or "small" Whisper models efficiently
- Low power for 24/7 operation
- **Recommended configuration**: `--model base`

### 💰 Best Budget: **Raspberry Pi 5 + Cloud API** ($80)
- Cheapest hardware
- Use OpenAI Whisper API for transcription
- ~$5-10/month in API costs (depending on radio activity)
- Acceptable if privacy isn't a concern

### ⚡ Best Performance: **Keep RTX 3060 PC**
- Already owned
- Best transcription speed
- Can run any Whisper model
- Accept higher power costs (~$20/month)
- Good for development, deploy to Jetson later

### 🔋 Lowest Power: **Jetson Orin Nano 4GB** ($199)
- 5-7W operation
- Limited to "tiny" or "base" models
- Still adequate for radio transcription
- Great for solar/battery operation

### 🔧 Most Flexible: **AMD Ryzen Mini PC** ($400-600)
- More powerful than Jetson
- x86 compatibility (easier software)
- Can run "medium" or "large" Whisper models
- Higher power than Jetson but still reasonable

---

## Development Strategy

### Recommended Approach

1. **Development Phase**: Use RTX 3060 PC
   - Fast iteration
   - Test all Whisper models
   - Develop and debug system
   - No additional hardware purchase needed

2. **Deployment Phase**: Deploy to Jetson Orin Nano 8GB
   - Low power for 24/7 operation
   - Dedicated device
   - Use "base" or "small" Whisper model
   - Final production setup

### Cost Comparison
- **PC only**: $0 upfront, ~$20/month power
- **Jetson only**: $299 upfront, ~$1/month power
- **PC + Jetson**: $299 upfront, develop on PC, deploy to Jetson

**Break-even point**: ~16 months if buying Jetson vs running PC 24/7

---

## Matrix Portal M4 Compatibility

All options above can serve the API for the Matrix Portal M4:
- Matrix Portal connects to API server via WiFi
- Polls `/transcriptions/latest` endpoint
- Hardware choice doesn't affect Matrix Portal code

---

## Final Recommendation

**For this project**: Start with your **RTX 3060 PC** for development, then decide if you want to deploy to a **Jetson Orin Nano 8GB** for production 24/7 operation.

**Why**:
- ✅ No upfront cost to get started
- ✅ Best development experience
- ✅ Can test all Whisper models
- ✅ Option to deploy to Jetson later if power costs are a concern
- ✅ Can run PC only during active monitoring hours

If you need 24/7 operation immediately and want to minimize power costs, purchase the **Jetson Orin Nano 8GB** now.
