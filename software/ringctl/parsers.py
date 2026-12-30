"""Per-command output parsers.

Empty by design on day one. Add an entry here only once you've confirmed,
against your real unit's logged output (see hardware/first-capture.log and
logs/session-*.log), what a command's response actually looks like. Until
then, ringctl publishes raw text for every command and that's the right
behavior — guessing a parse format from a third-party wiki's command *names*
alone would be worse than no parser at all.

Each parser: Callable[[str], dict] — takes the raw (echo/prompt-stripped)
response text, returns a dict suitable for MQTT/JSON publication. Raise
ValueError if the text doesn't match what you expected; the caller falls
back to raw passthrough on any exception.
"""

from __future__ import annotations

from typing import Callable

ParserFn = Callable[[str], dict]

PARSERS: dict[str, ParserFn] = {
    # Example of the shape to fill in once confirmed against your unit:
    #
    # def parse_build_number(text: str) -> dict:
    #     return {"build_number": text.strip()}
    #
    # PARSERS["buildNumber"] = parse_build_number
}


def parse(command: str, raw_text: str) -> dict:
    fn = PARSERS.get(command)
    if fn is None:
        return {"raw": raw_text}
    try:
        return fn(raw_text)
    except Exception as exc:  # noqa: BLE001 - deliberately broad, this is a fallback path
        return {"raw": raw_text, "parse_error": str(exc)}
