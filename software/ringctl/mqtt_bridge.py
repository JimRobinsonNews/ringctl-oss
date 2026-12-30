"""Thin MQTT publisher. Kept separate from serial_client so the serial layer
has zero dependency on whether MQTT is configured — raw logging always
happens regardless."""

from __future__ import annotations

import json
import logging

import paho.mqtt.client as mqtt

logger = logging.getLogger("ringctl.mqtt")


class MqttBridge:
    def __init__(self, host: str, port: int, topic_prefix: str,
                 username: str | None = None, password: str | None = None):
        self.topic_prefix = topic_prefix.rstrip("/")
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if username:
            self.client.username_pw_set(username, password)
        self.client.connect(host, port)
        self.client.loop_start()
        logger.info("MQTT connected: %s:%s prefix=%s", host, port, self.topic_prefix)

    def publish_event(self, command: str, parsed: dict) -> None:
        topic = f"{self.topic_prefix}/{command}"
        self.client.publish(topic, json.dumps(parsed), qos=1)
        if "raw" in parsed:
            self.client.publish(f"{topic}/raw", parsed["raw"], qos=0)

    def close(self) -> None:
        self.client.loop_stop()
        self.client.disconnect()
