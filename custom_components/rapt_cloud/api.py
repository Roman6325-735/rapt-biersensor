"""Kleiner Client fuer die RAPT-Cloud: Login mit E-Mail + API-Secret, Pills abfragen."""

import logging
import time

import aiohttp

from .const import CLIENT_ID, URL_HYDROMETERS, URL_TOKEN

_LOGGER = logging.getLogger(__name__)


class RaptAuthError(Exception):
    """E-Mail oder API-Secret falsch."""


class RaptApiError(Exception):
    """RAPT nicht erreichbar oder unerwartete Antwort."""


class RaptClient:
    def __init__(self, session: aiohttp.ClientSession, email: str, secret: str) -> None:
        self._session = session
        self._email = email
        self._secret = secret
        self._token = None
        self._expires = 0.0

    async def _login(self) -> None:
        data = {
            "client_id": CLIENT_ID,
            "grant_type": "password",
            "username": self._email,
            "password": self._secret,
        }
        try:
            async with self._session.post(URL_TOKEN, data=data, timeout=aiohttp.ClientTimeout(total=30)) as r:
                body = await r.json(content_type=None)
                if r.status in (400, 401):
                    _LOGGER.warning("RAPT-Login abgelehnt: %s", body)
                    raise RaptAuthError(str(body))
                if r.status != 200 or "access_token" not in body:
                    raise RaptApiError(f"Token-Antwort {r.status}: {body}")
        except aiohttp.ClientError as err:
            raise RaptApiError(str(err)) from err
        self._token = body["access_token"]
        # eine Minute vor Ablauf neu anmelden
        self._expires = time.monotonic() + max(60, int(body.get("expires_in", 3600)) - 60)

    async def hydrometers(self) -> list:
        """Liste aller Pills des Kontos (mit letzten Werten)."""
        for attempt in (1, 2):
            if self._token is None or time.monotonic() >= self._expires:
                await self._login()
            try:
                async with self._session.get(
                    URL_HYDROMETERS,
                    headers={"Authorization": f"Bearer {self._token}"},
                    timeout=aiohttp.ClientTimeout(total=30),
                ) as r:
                    if r.status == 401 and attempt == 1:
                        self._token = None  # Token abgelaufen: neu anmelden
                        continue
                    if r.status == 429:
                        raise RaptApiError("RAPT: zu viele Anfragen (429), naechster Versuch spaeter")
                    if r.status != 200:
                        raise RaptApiError(f"GetHydrometers {r.status}: {(await r.text())[:200]}")
                    data = await r.json(content_type=None)
            except aiohttp.ClientError as err:
                raise RaptApiError(str(err)) from err
            if not isinstance(data, list):
                raise RaptApiError(f"Unerwartete Antwort: {str(data)[:200]}")
            return data
        raise RaptAuthError("Anmeldung fehlgeschlagen")
