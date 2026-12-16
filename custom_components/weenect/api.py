"""Client for the weenect API v5, exposing trackers in the v4 shape the entities read."""

from __future__ import annotations

import asyncio
import socket
import time
from datetime import date
from typing import Any

import aiohttp

API_URL = "https://api.weenect.com/v5"
PAYMENT_URL = "https://api.payment.weenect.com"
SUBSCRIPTION_TTL = 3600

MODES = ["eco", "smart", "active", "active_plus"]
RING_SECONDS = 10
VIBRATION_COUNT = 5
SUPER_LIVE_MINUTES = 1


class WeenectError(Exception):
    """Generic weenect exception."""


class WeenectConnectionError(WeenectError):
    """weenect connection exception."""


def format_duration(seconds: int | None) -> str | None:
    """Turn 300 into "5M", the duration format of the v4 API."""
    if seconds is None:
        return None
    if seconds and seconds % 3600 == 0:
        return f"{seconds // 3600}H"
    if seconds and seconds % 60 == 0:
        return f"{seconds // 60}M"
    return f"{seconds}S"


def to_v4(tracker: dict[str, Any], mode: str | None, subscription: dict[str, Any] | None) -> dict[str, Any]:
    """Map a v5 tracker to the v4 fields the entities read."""
    position = tracker.get("position")
    next_charge = (subscription or {}).get("next_charge_at")
    remaining_days = (date.fromisoformat(next_charge) - date.today()).days if next_charge else None
    return {
        "id": tracker["id"],
        "name": tracker["name"],
        "type": tracker.get("type", ""),
        "firmware": tracker.get("firmware", ""),
        "sim": tracker.get("sim", ""),
        "imei": tracker.get("imei", ""),
        "freq_mode": mode,
        "last_freq_mode": format_duration(tracker.get("last_freq_mode_sec")),
        "sensor_mode": (position or {}).get("sensor_status"),
        "last_sensor_mode": (position or {}).get("sensor_status"),
        "sos_phone": tracker.get("sos_phone"),
        "call_usage": tracker.get("call_usage"),
        "call_max_threshold": tracker.get("call_max_threshold"),
        "remaining_days": remaining_days,
        "expiration_date": next_charge,
        "subscription": {"next_charge_at": next_charge} if next_charge else None,
        "user": {"sms": tracker.get("sms")},
        "position": [
            {
                "latitude": position.get("latitude"),
                "longitude": position.get("longitude"),
                "radius": position.get("radius"),
                "battery": position.get("battery"),
                "gsm": position.get("gsm"),
                "is_online": position.get("is_online"),
                "valid_signal": position.get("accuracy_state") in ("GOOD", "MEDIUM"),
                "last_message": position.get("server_date"),
                "cellid": None,
                "satellites": None,
                "speed": None,
                "direction": None,
                "pdop": None,
            }
        ]
        if position
        else [],
    }


class AioWeenect:
    """Main class for handling connections with weenect."""

    def __init__(
        self,
        password: str,
        username: str,
        request_timeout: int = 10,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self.username = username
        self.password = password
        self.request_timeout = request_timeout
        self._session = session
        self._close_session = False
        self._auth_token: str | None = None
        self._subscriptions: dict[int, tuple[float, dict[str, Any] | None]] = {}

    async def login(self) -> None:
        """Log into the weenect API and keep the bearer token."""
        response = await self.request(
            f"{API_URL}/auth/login",
            method="POST",
            json_data={"email": self.username, "password": self.password},
        )
        self._auth_token = f"Bearer {response['access_token']}"

    async def authenticated_request(self, url: str, method: str = "GET", json_data: dict | None = None) -> Any:
        """Request with the token, logging in again once when it expired."""
        if self._auth_token is None:
            await self.login()
        try:
            return await self.request(url, method, json_data, self._auth_token)
        except aiohttp.ClientResponseError as exception:
            if exception.status != 401:
                raise
        await self.login()
        return await self.request(url, method, json_data, self._auth_token)

    async def request(
        self,
        url: str,
        method: str = "GET",
        json_data: dict | None = None,
        token: str | None = None,
    ) -> Any:
        """Handle a request to the weenect API."""
        if self._session is None:
            self._session = aiohttp.ClientSession()
            self._close_session = True
        headers = {"Authorization": token} if token else {}
        try:
            async with asyncio.timeout(self.request_timeout):
                response = await self._session.request(method, url, json=json_data, headers=headers)
        except TimeoutError as exception:
            raise WeenectConnectionError("Timeout occurred while connecting to the weenect API.") from exception
        except (aiohttp.ClientError, socket.gaierror) as exception:
            raise WeenectConnectionError("Error occurred while communicating with the weenect API.") from exception
        if response.status == 401:
            response.raise_for_status()
        if response.status >= 400:
            raise WeenectError(f"weenect API returned {response.status}: {await response.text()}")
        if "application/json" in response.headers.get("Content-Type", ""):
            return await response.json()
        return await response.text()

    async def _subscription(self, tracker_id: int) -> dict[str, Any] | None:
        """Active subscription of a tracker, cached: it changes once a year."""
        cached = self._subscriptions.get(tracker_id)
        if cached and time.monotonic() - cached[0] < SUBSCRIPTION_TTL:
            return cached[1]
        try:
            response = await self.authenticated_request(f"{PAYMENT_URL}/tracker/{tracker_id}/subscriptions")
            active = [s for s in response.get("tracker_subscriptions", []) if s.get("status") == "active"]
            subscription = active[0] if active else None
        except WeenectError:
            subscription = cached[1] if cached else None
        self._subscriptions[tracker_id] = (time.monotonic(), subscription)
        return subscription

    async def get_trackers(self) -> dict[str, Any]:
        """Return all trackers, as {"items": [...]} like the v4 API."""
        items = []
        for tracker in await self.authenticated_request(f"{API_URL}/user/trackers"):
            mode = await self.authenticated_request(f"{API_URL}/user/tracker/{tracker['id']}/mode")
            items.append(to_v4(tracker, mode.get("name"), await self._subscription(tracker["id"])))
        return {"items": items}

    async def set_update_interval(self, tracker_id: str, update_interval: str) -> None:
        """Set the tracker mode: one of MODES."""
        await self.authenticated_request(
            f"{API_URL}/user/tracker/{tracker_id}/mode", method="PATCH", json_data={"name": update_interval}
        )

    async def activate_super_live(self, tracker_id: str) -> None:
        await self.authenticated_request(
            f"{API_URL}/user/tracker/{tracker_id}/superlive",
            method="POST",
            json_data={"duration": SUPER_LIVE_MINUTES * 60},
        )

    async def refresh_location(self, tracker_id: str) -> None:
        await self.authenticated_request(f"{API_URL}/user/tracker/{tracker_id}/refresh", method="POST")

    async def vibrate(self, tracker_id: str) -> None:
        await self.authenticated_request(
            f"{API_URL}/user/tracker/{tracker_id}/vibrate",
            method="POST",
            json_data={"vibration_duration": 1, "vibration_count": VIBRATION_COUNT},
        )

    async def ring(self, tracker_id: str) -> None:
        await self.authenticated_request(
            f"{API_URL}/user/tracker/{tracker_id}/ring", method="POST", json_data={"duration": RING_SECONDS}
        )

    async def close(self) -> None:
        if self._session and self._close_session:
            await self._session.close()
