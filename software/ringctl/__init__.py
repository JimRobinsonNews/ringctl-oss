"""ringctl — open-source control software for the original (gen 1) Ring
Video Doorbell, talking to the board's documented UART debug shell.

This package makes no assumptions that aren't either (a) documented in
docs/protocol.md with a source, or (b) confirmed against a real device and
recorded in hardware/first-capture.log. Anything else is logged raw and
left unparsed rather than guessed at.
"""

__version__ = "0.1.0"
