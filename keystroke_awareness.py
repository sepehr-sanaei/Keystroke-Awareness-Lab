"""Consent-based keystroke awareness demonstration for controlled lab use."""

from __future__ import annotations

import argparse
import os
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, TextIO


CONSENT_PHRASE = "I CONSENT"
MAX_DURATION_SECONDS = 300


def format_key(key: object) -> str:
    """Return a readable representation of a pynput key event."""
    char = getattr(key, "char", None)
    if char is not None:
        return char

    key_name = str(key).replace("Key.", "")
    special_keys = {
        "space": "[SPACE]",
        "enter": "[ENTER]",
        "tab": "[TAB]",
        "backspace": "[BACKSPACE]",
        "delete": "[DELETE]",
        "ctrl_l": "[CTRL]",
        "ctrl_r": "[CTRL]",
        "alt_l": "[ALT]",
        "alt_r": "[ALT]",
        "shift": "[SHIFT]",
        "shift_r": "[SHIFT]",
        "cmd": "[CMD]",
        "cmd_r": "[CMD]",
        "up": "[UP]",
        "down": "[DOWN]",
        "left": "[LEFT]",
        "right": "[RIGHT]",
        "home": "[HOME]",
        "end": "[END]",
        "page_up": "[PAGE UP]",
        "page_down": "[PAGE DOWN]",
    }
    if key_name.startswith("f") and key_name[1:].isdigit():
        return f"[{key_name.upper()}]"
    return special_keys.get(key_name, f"[{key_name.upper()}]")


class KeystrokeAwarenessLab:
    """Run a visible, time-limited, local keystroke-recording session."""

    def __init__(self, output_dir: Path, duration_seconds: int) -> None:
        self.output_dir = output_dir
        self.duration_seconds = duration_seconds
        self.is_logging = False
        self.listener: Any | None = None
        self.log_handle: TextIO | None = None
        self.timer: threading.Timer | None = None
        self.log_file = output_dir / (
            f"awareness_session_{datetime.now():%Y%m%d_%H%M%S}.txt"
        )

    def _write_event(self, value: str) -> None:
        if self.log_handle is None:
            return
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.log_handle.write(f"[{timestamp}] {value}\n")

    def on_press(self, key: object) -> None:
        if not self.is_logging:
            return
        value = format_key(key)
        self._write_event(value)
        print(f"  {value}")

    def toggle(self) -> None:
        self.is_logging = not self.is_logging
        status = "ENABLED" if self.is_logging else "PAUSED"
        self._write_event(f"--- RECORDING {status} ---")
        print(f"\nRecording: {status}\n")

    def stop(self, reason: str) -> None:
        self.is_logging = False
        self._write_event(f"--- SESSION ENDED: {reason} ---")
        print(f"\nSession ended: {reason}")
        if self.listener is not None:
            self.listener.stop()

    def _open_log(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(self.log_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        self.log_handle = os.fdopen(descriptor, "w", encoding="utf-8", buffering=1)
        self._write_event("--- AUTHORIZED AWARENESS SESSION STARTED ---")

    def start(self) -> None:
        from pynput import keyboard

        self._open_log()
        print("=" * 58)
        print("KEYSTROKE AWARENESS LAB — AUTHORIZED SESSION")
        print("F12: start/pause recording | ESC: stop and quit")
        print(f"Automatic stop: {self.duration_seconds} seconds")
        print(f"Local log: {self.log_file}")
        print("Do not enter real passwords or personal information.")
        print("=" * 58)

        def on_press_global(key: object) -> bool | None:
            if key == keyboard.Key.f12:
                self.toggle()
                return None
            if key == keyboard.Key.esc:
                self.stop("ESC pressed")
                return False
            self.on_press(key)
            return None

        self.timer = threading.Timer(
            self.duration_seconds, self.stop, args=("time limit reached",)
        )
        self.timer.daemon = True
        self.timer.start()

        try:
            with keyboard.Listener(on_press=on_press_global) as listener:
                self.listener = listener
                listener.join()
        finally:
            if self.timer is not None:
                self.timer.cancel()
            if self.log_handle is not None:
                self.log_handle.close()


def confirm_consent() -> bool:
    print("WARNING: This program observes keyboard input across the active desktop.")
    print("Run it only on a device you own or have explicit permission to test.")
    print("Use fake test data and close password managers, banking sites, and private chats.")
    response = input(f'Type "{CONSENT_PHRASE}" to begin: ')
    return response == CONSENT_PHRASE


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--duration",
        type=int,
        default=120,
        help=f"session duration in seconds (1-{MAX_DURATION_SECONDS}; default: 120)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("logs"),
        help="directory for local session logs (default: ./logs)",
    )
    args = parser.parse_args()
    if not 1 <= args.duration <= MAX_DURATION_SECONDS:
        parser.error(f"--duration must be between 1 and {MAX_DURATION_SECONDS}")
    return args


def main() -> int:
    args = parse_args()
    if not confirm_consent():
        print("Consent was not confirmed. Nothing was recorded.")
        return 1

    try:
        KeystrokeAwarenessLab(args.output_dir, args.duration).start()
    except (OSError, RuntimeError) as error:
        print(f"Unable to start the lab: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
