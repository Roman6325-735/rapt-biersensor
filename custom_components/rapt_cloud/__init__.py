"""RAPT Cloud (altes Portal app.rapt.io) fuer Home Assistant.

Fragt per Login (E-Mail + API-Secret) alle 5 min die Werte der RAPT Pill ab.
Nur ausgehende Verbindungen, HA muss von aussen nicht erreichbar sein.
Achtung: RAPT schaltet das alte Portal am 31.12.2026 ab.
"""

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import RaptApiError, RaptAuthError, RaptClient
from .const import CONF_EMAIL, CONF_SECRET, DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    client = RaptClient(async_get_clientsession(hass), entry.data[CONF_EMAIL], entry.data[CONF_SECRET])

    async def _update():
        try:
            pills = await client.hydrometers()
        except RaptAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except RaptApiError as err:
            raise UpdateFailed(str(err)) from err
        # nach MAC-Adresse ablegen (bleibt gleich, auch wenn die Pill umbenannt wird)
        return {p.get("macAddress") or p.get("id"): p for p in pills if p.get("deviceType", "Hydrometer") == "Hydrometer"}

    coordinator = DataUpdateCoordinator(
        hass, _LOGGER, name=DOMAIN, update_method=_update, update_interval=timedelta(seconds=SCAN_INTERVAL)
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
