#!/usr/bin/env python3
"""
Radio Transcription Service

Monitors trunk-recorder output directory for new audio files,
transcribes them using OpenAI Whisper, and stores transcriptions.
"""

import os
import sys
import json
import time
import threading
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from collections import deque

import whisper
import torch
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


@dataclass
class Transcription:
    """Represents a single radio transmission transcription"""
    timestamp: str
    talkgroup: str
    duration: float
    filename: str
    text: str
    confidence: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


class TranscriptionDatabase:
    """Simple in-memory database for transcriptions"""

    def __init__(self, max_size: int = 1000):
        self.transcriptions: deque = deque(maxlen=max_size)
        self.lock = threading.Lock()

    def add(self, transcription: Transcription):
        """Add a new transcription"""
        with self.lock:
            self.transcriptions.append(transcription)
            print(f"[DB] Added transcription: {transcription.talkgroup} - {transcription.text[:50]}...")

    def get_recent(self, limit: int = 10) -> List[Transcription]:
        """Get the most recent transcriptions"""
        with self.lock:
            return list(self.transcriptions)[-limit:]

    def get_all(self) -> List[Transcription]:
        """Get all transcriptions"""
        with self.lock:
            return list(self.transcriptions)

    def get_by_talkgroup(self, talkgroup: str, limit: int = 10) -> List[Transcription]:
        """Get transcriptions for a specific talkgroup"""
        with self.lock:
            filtered = [t for t in self.transcriptions if t.talkgroup == talkgroup]
            return filtered[-limit:]


class WhisperTranscriber:
    """Handles audio transcription using OpenAI Whisper"""

    def __init__(self, model_name: str = "base", device: Optional[str] = None):
        """
        Initialize Whisper model

        Args:
            model_name: Whisper model size (tiny, base, small, medium, large)
            device: Device to run on (cuda, cpu, or None for auto-detect)
        """
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"

        self.device = device
        print(f"[Whisper] Loading {model_name} model on {device}...")
        self.model = whisper.load_model(model_name, device=device)
        print(f"[Whisper] Model loaded successfully")

    def transcribe(self, audio_path: str) -> tuple[str, float]:
        """
        Transcribe an audio file

        Returns:
            Tuple of (transcribed_text, confidence_score)
        """
        try:
            result = self.model.transcribe(
                audio_path,
                fp16=(self.device == "cuda"),
                language="en"
            )

            text = result["text"].strip()

            # Calculate average confidence from segments
            segments = result.get("segments", [])
            if segments:
                avg_confidence = sum(s.get("no_speech_prob", 0) for s in segments) / len(segments)
                confidence = 1.0 - avg_confidence
            else:
                confidence = 0.5

            return text, confidence

        except Exception as e:
            print(f"[Whisper] Error transcribing {audio_path}: {e}")
            return "", 0.0


class RadioFileHandler(FileSystemEventHandler):
    """Watches for new audio files from trunk-recorder"""

    def __init__(self, transcriber: WhisperTranscriber, database: TranscriptionDatabase):
        self.transcriber = transcriber
        self.database = database
        self.processing = set()

    def on_created(self, event):
        """Called when a new file is created"""
        if event.is_directory:
            return

        filepath = event.src_path

        # Only process .wav files
        if not filepath.endswith('.wav'):
            return

        # Avoid processing the same file twice
        if filepath in self.processing:
            return

        self.processing.add(filepath)

        # Process in a separate thread to avoid blocking the watcher
        thread = threading.Thread(target=self._process_file, args=(filepath,))
        thread.daemon = True
        thread.start()

    def _process_file(self, filepath: str):
        """Process a single audio file"""
        try:
            # Wait for file to be fully written
            time.sleep(1)

            # Check if file still exists and is readable
            if not os.path.exists(filepath):
                print(f"[Handler] File disappeared: {filepath}")
                return

            print(f"\n[Handler] Processing: {filepath}")

            # Parse filename: {timestamp}-{talkgroup_id}-{duration}.wav
            filename = os.path.basename(filepath)
            parts = filename.replace('.wav', '').split('-')

            if len(parts) >= 3:
                timestamp_str = parts[0]
                talkgroup = parts[1]
                duration = float(parts[2])
            else:
                # Fallback if filename format is different
                timestamp_str = str(int(time.time()))
                talkgroup = "unknown"
                duration = 0.0

            # Convert timestamp
            try:
                timestamp = datetime.fromtimestamp(int(timestamp_str)).isoformat()
            except:
                timestamp = datetime.now().isoformat()

            # Transcribe audio
            print(f"[Handler] Transcribing talkgroup {talkgroup}...")
            text, confidence = self.transcriber.transcribe(filepath)

            if text:
                # Create transcription object
                transcription = Transcription(
                    timestamp=timestamp,
                    talkgroup=talkgroup,
                    duration=duration,
                    filename=filename,
                    text=text,
                    confidence=confidence
                )

                # Add to database
                self.database.add(transcription)
                print(f"[Handler] ✓ Transcribed: \"{text}\"")
            else:
                print(f"[Handler] ✗ No speech detected in {filename}")

        except Exception as e:
            print(f"[Handler] Error processing {filepath}: {e}")

        finally:
            self.processing.discard(filepath)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Radio Transcription Service")
    parser.add_argument(
        "--watch-dir",
        default="../trunk-recorder/recordings",
        help="Directory to watch for new recordings"
    )
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base)"
    )
    parser.add_argument(
        "--device",
        default=None,
        choices=["cuda", "cpu"],
        help="Device to run Whisper on (default: auto-detect)"
    )
    parser.add_argument(
        "--max-transcriptions",
        type=int,
        default=1000,
        help="Maximum number of transcriptions to keep in memory"
    )

    args = parser.parse_args()

    # Create watch directory if it doesn't exist
    watch_dir = Path(args.watch_dir)
    watch_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("Radio Transcription Service")
    print("=" * 70)
    print(f"Watch Directory: {watch_dir.absolute()}")
    print(f"Whisper Model: {args.model}")
    print(f"Device: {args.device or 'auto-detect'}")
    print("=" * 70)

    # Initialize components
    database = TranscriptionDatabase(max_size=args.max_transcriptions)
    transcriber = WhisperTranscriber(model_name=args.model, device=args.device)

    # Set up file watcher
    event_handler = RadioFileHandler(transcriber, database)
    observer = Observer()
    observer.schedule(event_handler, str(watch_dir), recursive=False)
    observer.start()

    print(f"\n[Watcher] Monitoring {watch_dir} for new audio files...")
    print("[Watcher] Press Ctrl+C to stop\n")

    # Store database reference globally for API access
    global_database = database

    # Start API server in a separate thread
    from api_server import start_api_server
    api_thread = threading.Thread(
        target=start_api_server,
        args=(database, 5000),
        daemon=True
    )
    api_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[Watcher] Stopping...")
        observer.stop()

    observer.join()
    print("[Watcher] Stopped")


if __name__ == "__main__":
    main()
