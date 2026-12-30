"""Command-line entry points.

    python3 -m ringctl.cli discover --port /dev/ttyUSB0
    python3 -m ringctl.cli probe buildNumber --config config.yaml
    python3 -m ringctl.cli serve --config config.yaml
"""

from __future__ import annotations

import logging
from pathlib import Path

import click
import yaml

from .serial_client import RawLogger, RingDoorbellSerial, SerialConfig
from .parsers import parse

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger("ringctl.cli")


def _load_config(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


@click.group()
def main() -> None:
    pass


@main.command()
@click.option("--port", required=True, help="Serial device, e.g. /dev/ttyUSB0")
@click.option("--baud", default=115200, show_default=True)
@click.option("--prompt", default="F5->", show_default=True)
@click.option("--log-dir", default="./logs", show_default=True)
def discover(port: str, baud: int, prompt: str, log_dir: str) -> None:
    """Open the port, do nothing destructive, log the raw banner/prompt.

    This is the first command to run against a real unit. It tells you
    whether you have the right baud rate and whether the documented prompt
    actually shows up on this board revision.
    """
    raw_logger = RawLogger(log_dir)
    cfg = SerialConfig(port=port, baud=baud, prompt=prompt)
    click.echo(f"Opening {port} at {baud} baud, looking for prompt {prompt!r} ...")
    try:
        with RingDoorbellSerial(cfg, raw_logger) as dev:
            banner = dev.connect()
            click.echo("--- raw banner/prompt text ---")
            click.echo(banner if banner else "(nothing received before timeout)")
            click.echo("-------------------------------")
            click.echo(f"Full session log: {raw_logger.path}")
    finally:
        raw_logger.close()


@main.command()
@click.argument("command")
@click.option("--config", "config_path", default="config.yaml", show_default=True)
def probe(command: str, config_path: str) -> None:
    """Send one documented shell command and print the raw + parsed result.

    Run this once per command in docs/protocol.md against your real unit
    before trusting anything in parsers.py.
    """
    cfg_dict = _load_config(config_path)
    s = cfg_dict["serial"]
    raw_logger = RawLogger(cfg_dict["logging"]["raw_log_dir"])
    cfg = SerialConfig(port=s["port"], baud=s["baud"], prompt=s["prompt"], timeout=s["timeout"])
    try:
        with RingDoorbellSerial(cfg, raw_logger) as dev:
            dev.connect()
            raw = dev.send_command(command)
            parsed = parse(command, raw)
            click.echo(f"--- raw response to {command!r} ---")
            click.echo(raw)
            click.echo(f"--- parsed ---")
            click.echo(parsed)
    finally:
        raw_logger.close()


@main.command()
@click.option("--config", "config_path", default="config.yaml", show_default=True)
def serve(config_path: str) -> None:
    """Run the persistent service: keeps the serial connection open,
    bridges confirmed events to MQTT, and serves the local HTTP API.

    This is the long-running mode for the Pi / systemd unit. It intentionally
    does nothing clever yet beyond connect + log + (optionally) publish —
    the polling/event loop gets filled in once probe results confirm which
    commands on this real unit actually signal motion/ring events on their
    own vs. need to be polled.
    """
    cfg_dict = _load_config(config_path)
    s = cfg_dict["serial"]
    raw_logger = RawLogger(cfg_dict["logging"]["raw_log_dir"])
    cfg = SerialConfig(port=s["port"], baud=s["baud"], prompt=s["prompt"], timeout=s["timeout"])

    bridge = None
    if cfg_dict.get("mqtt", {}).get("enabled"):
        from .mqtt_bridge import MqttBridge
        m = cfg_dict["mqtt"]
        bridge = MqttBridge(m["host"], m["port"], m["topic_prefix"], m.get("username"), m.get("password"))

    click.echo("ringctl serve: connecting ...")
    try:
        with RingDoorbellSerial(cfg, raw_logger) as dev:
            banner = dev.connect()
            logger.info("Connected. Banner: %r", banner)
            click.echo("Connected. This build does not yet poll for unsolicited")
            click.echo("events (motion/ring pushed by the board on its own) -")
            click.echo("that loop gets written once `probe` confirms whether")
            click.echo("this board pushes events or must be polled. For now,")
            click.echo("use `probe <command>` in another terminal to test.")
            import time
            while True:
                time.sleep(60)
    finally:
        raw_logger.close()
        if bridge:
            bridge.close()


if __name__ == "__main__":
    main()
