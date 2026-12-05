"""Audiolab infrared control."""
from .controller import Controller

async def async_setup_entry(hass, entry):
    entry.runtime_data = Controller(hass, {**entry.data, **entry.options})
    await hass.config_entries.async_forward_entry_setups(entry, ["media_player", "button"])
    return True

async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, ["media_player", "button"])
