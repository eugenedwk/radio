"""
Radio Transcription Display - Adafruit Matrix Portal M4

Displays real-time radio transcriptions on an RGB LED matrix.
Polls the transcription API server and scrolls text across the display.
"""

import time
import board
import displayio
import framebufferio
import rgbmatrix
import terminalio
from adafruit_display_text import label
from adafruit_bitmap_font import bitmap_font
import adafruit_requests as requests
import wifi
import socketpool
import ssl

# Import WiFi credentials from secrets.py
try:
    from secrets import secrets
except ImportError:
    print("WiFi credentials not found in secrets.py!")
    raise

# ==============================================================================
# Configuration
# ==============================================================================

# API Server Configuration
API_HOST = secrets.get("api_host", "192.168.1.100")  # Your PC/Jetson IP
API_PORT = secrets.get("api_port", 5000)
API_URL = f"http://{API_HOST}:{API_PORT}/transcriptions/latest"

# Polling interval (seconds)
POLL_INTERVAL = 3

# Display Configuration
SCROLL_SPEED = 0.05  # Seconds per pixel scroll
TEXT_COLOR = 0xFF0000  # Red (RGB hex)
TEXT_SCALE = 1

# Matrix Portal M4 built-in matrix configuration (64x32)
MATRIX_WIDTH = 64
MATRIX_HEIGHT = 32

# ==============================================================================
# Initialize Display
# ==============================================================================

# Release any existing displays
displayio.release_displays()

# Configure matrix
matrix = rgbmatrix.RGBMatrix(
    width=MATRIX_WIDTH,
    height=MATRIX_HEIGHT,
    bit_depth=6,
    rgb_pins=[
        board.MTX_R1, board.MTX_G1, board.MTX_B1,
        board.MTX_R2, board.MTX_G2, board.MTX_B2
    ],
    addr_pins=[
        board.MTX_ADDRA, board.MTX_ADDRB,
        board.MTX_ADDRC, board.MTX_ADDRD
    ],
    clock_pin=board.MTX_CLK,
    latch_pin=board.MTX_LAT,
    output_enable_pin=board.MTX_OE
)

# Create framebuffer display
display = framebufferio.FramebufferDisplay(matrix, auto_refresh=True)

# ==============================================================================
# WiFi Setup
# ==============================================================================

def connect_wifi():
    """Connect to WiFi network"""
    print(f"Connecting to {secrets['ssid']}...")

    try:
        wifi.radio.connect(secrets["ssid"], secrets["password"])
        print(f"Connected! IP: {wifi.radio.ipv4_address}")
        return True
    except Exception as e:
        print(f"WiFi connection failed: {e}")
        return False

# ==============================================================================
# API Functions
# ==============================================================================

def fetch_latest_transcription(pool):
    """
    Fetch the latest transcription from API server

    Returns:
        dict or None: Transcription data or None if failed
    """
    try:
        requests_session = requests.Session(pool, ssl.create_default_context())
        response = requests_session.get(API_URL, timeout=5)

        if response.status_code == 200:
            data = response.json()
            response.close()
            return data
        elif response.status_code == 404:
            # No transcriptions yet
            response.close()
            return None
        else:
            print(f"API error: {response.status_code}")
            response.close()
            return None

    except Exception as e:
        print(f"Error fetching transcription: {e}")
        return None

# ==============================================================================
# Display Functions
# ==============================================================================

def create_text_label(text, color=TEXT_COLOR):
    """Create a text label for the matrix display"""

    # Create a display group
    group = displayio.Group()

    # Try to use a bitmap font, fall back to built-in terminal font
    try:
        font = bitmap_font.load_font("/fonts/5x8.bdf")
    except:
        font = terminalio.FONT

    # Create text label
    text_label = label.Label(
        font,
        text=text,
        color=color,
        scale=TEXT_SCALE
    )

    # Position at top-left, but we'll scroll it
    text_label.x = MATRIX_WIDTH
    text_label.y = MATRIX_HEIGHT // 2

    group.append(text_label)

    return group, text_label

def scroll_text(display_group, text_label, text, duration=None):
    """
    Scroll text across the display

    Args:
        display_group: Display group containing the label
        text_label: The label to scroll
        text: Text content (for width calculation)
        duration: Optional max duration in seconds
    """
    # Calculate text width
    text_width = len(text) * 6 * TEXT_SCALE  # Approximate for 5x8 font

    # Scroll from right to left
    start_x = MATRIX_WIDTH
    end_x = -text_width

    start_time = time.monotonic()

    for x in range(start_x, end_x, -1):
        text_label.x = x

        # Show the group
        display.root_group = display_group

        time.sleep(SCROLL_SPEED)

        # Check if we should stop (duration limit or new data available)
        if duration and (time.monotonic() - start_time) > duration:
            break

    # Clear display after scroll
    display.root_group = None

def display_static_text(text, color=TEXT_COLOR, duration=3):
    """Display static text centered on screen"""
    group = displayio.Group()

    try:
        font = bitmap_font.load_font("/fonts/5x8.bdf")
    except:
        font = terminalio.FONT

    text_label = label.Label(
        font,
        text=text,
        color=color,
        scale=TEXT_SCALE
    )

    # Center the text
    text_label.x = (MATRIX_WIDTH - len(text) * 6) // 2
    text_label.y = MATRIX_HEIGHT // 2

    group.append(text_label)
    display.root_group = group

    time.sleep(duration)
    display.root_group = None

# ==============================================================================
# Main Loop
# ==============================================================================

def main():
    """Main application loop"""

    # Display startup message
    display_static_text("RADIO", color=0x00FF00, duration=2)
    display_static_text("MONITOR", color=0x00FF00, duration=2)

    # Connect to WiFi
    if not connect_wifi():
        display_static_text("WiFi FAIL", color=0xFF0000, duration=5)
        return

    display_static_text("ONLINE", color=0x00FF00, duration=2)

    # Create socket pool for HTTP requests
    pool = socketpool.SocketPool(wifi.radio)

    last_transcription_id = None
    error_count = 0

    print("Starting main loop...")

    while True:
        try:
            # Fetch latest transcription
            data = fetch_latest_transcription(pool)

            if data:
                # Create unique ID from timestamp + talkgroup
                current_id = f"{data.get('timestamp', '')}-{data.get('talkgroup', '')}"

                # Only display if it's a new transcription
                if current_id != last_transcription_id:
                    text = data.get('text', '')
                    talkgroup = data.get('talkgroup', 'Unknown')

                    if text:
                        print(f"\nNew transcription from TG {talkgroup}:")
                        print(f"  {text}")

                        # Format display text
                        display_text = f"TG{talkgroup}: {text}"

                        # Create and scroll the text
                        group, text_label = create_text_label(display_text)
                        scroll_text(group, text_label, display_text)

                        last_transcription_id = current_id
                        error_count = 0  # Reset error count on success
                    else:
                        print("Empty transcription received")
                else:
                    # Same transcription, waiting for new one
                    pass
            else:
                # No data available yet
                print("No transcriptions available")

        except Exception as e:
            error_count += 1
            print(f"Error in main loop: {e}")

            if error_count > 10:
                display_static_text("ERROR", color=0xFF0000, duration=2)
                # Try to reconnect WiFi
                if not connect_wifi():
                    display_static_text("OFFLINE", color=0xFF0000, duration=2)
                error_count = 0

        # Wait before next poll
        time.sleep(POLL_INTERVAL)

# ==============================================================================
# Entry Point
# ==============================================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped by user")
        display.root_group = None
    except Exception as e:
        print(f"Fatal error: {e}")
        display_static_text("FATAL", color=0xFF0000, duration=5)
