"""Live OSC control input for the installation.

Listens for ``/sensitivity <float>`` on UDP and forwards clamped values to a
callback. Uses python-osc's asyncio UDP server; no new dependency.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Callable

from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import AsyncIOOSCUDPServer

from .sensitivity import clamp_sensitivity

logger = logging.getLogger(__name__)


class SensitivityControl:
    """UDP OSC listener that clamps and forwards live sensitivity values."""

    def __init__(
        self,
        on_sensitivity: Callable[[float], None],
        host: str = "0.0.0.0",
        port: int = 9091,
    ) -> None:
        self._on_sensitivity = on_sensitivity
        self.host = host
        self.port = port
        self._dispatcher = Dispatcher()
        self._dispatcher.map("/sensitivity", self._handle)
        self._transport: asyncio.BaseTransport | None = None

    def _handle(self, address: str, *args: object) -> None:
        if not args:
            logger.warning("control: /sensitivity missing value")
            return
        raw = args[0]
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            logger.warning("control: invalid /sensitivity value %r", raw)
            return
        try:
            value = clamp_sensitivity(float(raw))
        except (TypeError, ValueError):
            logger.warning("control: invalid /sensitivity value %r", raw)
            return
        self._on_sensitivity(value)

    async def start(self) -> int:
        loop = asyncio.get_running_loop()
        server = AsyncIOOSCUDPServer(
            (self.host, self.port), self._dispatcher, loop)
        transport, _ = await server.create_serve_endpoint()
        self._transport = transport
        self.port = transport.get_extra_info("sockname")[1]
        return self.port

    def stop(self) -> None:
        transport, self._transport = self._transport, None
        if transport is not None:
            transport.close()


__all__ = ["SensitivityControl"]
