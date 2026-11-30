"""Einrichtung: E-Mail des RAPT-Kontos + API-Secret (app.rapt.io -> Account -> API Secrets)."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import RaptApiError, RaptAuthError, RaptClient
from .const import CONF_EMAIL, CONF_SECRET, DOMAIN

SCHEMA = vol.Schema({vol.Required(CONF_EMAIL): str, vol.Required(CONF_SECRET): str})


class RaptCloudConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            client = RaptClient(async_get_clientsession(self.hass), email, user_input[CONF_SECRET].strip())
            try:
                pills = await client.hydrometers()
            except RaptAuthError:
                errors["base"] = "invalid_auth"
            except RaptApiError:
                errors["base"] = "cannot_connect"
            else:
                if not pills:
                    errors["base"] = "no_pills"
                else:
                    await self.async_set_unique_id(email.lower())
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"RAPT: {email}",
                        data={CONF_EMAIL: email, CONF_SECRET: user_input[CONF_SECRET].strip()},
                    )
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_user()
