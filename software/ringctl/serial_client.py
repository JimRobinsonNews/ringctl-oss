"""Serial client for the Ring gen-1 doorbell's UART debug shell.

Deliberately conservative: every exchange is logged raw before anything else
happens to it. Parsing documented-but-unverified command output is a
separate, optional step (see parsers.py), not something this module assumes.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path

import serial

logger = logging.getLogger("ringctl.serial")


@dataclass
class SerialConfig:
    port: str
    baud: int = 115200
    prompt: str = "F5->"
    timeout: float = 5.0


class RawLogger:
    """Appends every raw exchange to a timestamped file. Never drops data,
    never waits on parsing — this is the thing you want even if every
    other layer of this project is wrong about the board's behavior."""

    def __init__(self, log_dir: str | Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.log_dir / time.strftime("session-%Y%m%dT%H%M%S.log")
        self._fh = open(self.path, "a", buffering=1, encoding="utf-8", errors="replace")
        logger.info("Raw session log: %s", self.path)

    def write(self, direction: str, data: str) -> None:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        self._fh.write(f"[{ts}] {direction}: {data!r}\n")

    def close(self) -> None:
        self._fh.close()


class RingDoorbellSerial:
    """Low-level connection to the doorbell's debug shell.

    Usage:
        with RingDoorbellSerial(cfg, raw_logger) as dev:
            banner = dev.connect()
            resp = dev.send_command("buildNumber")
    """

    def __init__(self, cfg: SerialConfig, raw_logger: RawLogger):
        self.cfg = cfg
        self.raw_logger = raw_logger
        self._ser: serial.Serial | None = None

    def __enter__(self) -> "RingDoorbellSerial":
        self._ser = serial.Serial(
            port=self.cfg.port,
            baudrate=self.cfg.baud,
            timeout=self.cfg.timeout,
        )
        return self

    def __exit__(self, *exc) -> None:
        if self._ser is not None:
            self._ser.close()

    def connect(self) -> str:
        """Send a newline, wait for the prompt, return whatever banner/text
        appeared before it. This is intentionally the very first thing this
        project does against real hardware — see discover() in cli.py."""
        assert self._ser is not None, "use as a context manager"
        self._ser.reset_input_buffer()
        self._ser.write(b"\r\n")
        self.raw_logger.write("TX", "\\r\\n")
        banner = self._read_until_prompt()
        return banner

    def send_command(self, command: str) -> str:
        """Send one command line, capture everything up to the next prompt.
        Returns the raw text with the echoed command and trailing prompt
        stripped where that's unambiguous; otherwise returns it untouched
        and lets the caller (or a parser) deal with it."""
        assert self._ser is not None, "use as a context manager"
        line = command.strip() + "\r\n"
        self._ser.write(line.encode("ascii", errors="replace"))
        self.raw_logger.write("TX", command)
        raw = self._read_until_prompt()
        self.raw_logger.write("RX", raw)
        return _strip_echo_and_prompt(raw, command, self.cfg.prompt)

    def _read_until_prompt(self) -> str:
        assert self._ser is not None
        buf = bytearray()
        deadline = time.time() + self.cfg.timeout
        prompt_bytes = self.cfg.prompt.encode("ascii", errors="replace")
        while time.time() < deadline:
            chunk = self._ser.read(self._ser.in_waiting or 1)
            if chunk:
                buf.extend(chunk)
                if prompt_bytes in buf:
                    break
            else:
                time.sleep(0.05)
        text = buf.decode("ascii", errors="replace")
        self.raw_logger.write("RX-RAW", text)
        return text


def _strip_echo_and_prompt(raw: str, command: str, prompt: str) -> str:
    text = raw
    if text.startswith(command):
        text = text[len(command):]
    if text.endswith(prompt):
        text = text[: -len(prompt)]
    return text.strip("\r\n")
