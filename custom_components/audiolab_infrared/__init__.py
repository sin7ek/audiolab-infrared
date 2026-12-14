"""Audiolab infrared control."""
from .controller import Controller
from .virtual_trigger import VirtualTrigger

async def async_setup_entry(hass, entry):
    entry.runtime_data = Controller(hass, {**entry.data, **entry.options})
    await hass.config_entries.async_forward_entry_setups(entry, ["media_player", "button"])
    if entry.runtime_data.data.get('trigger_source', 'disabled') != 'disabled':
        trigger = VirtualTrigger(hass, entry.runtime_data)
        entry.runtime_data.virtual_trigger = trigger
        trigger.start(entry)
    return True

async def async_unload_entry(hass, entry):
    unloaded = await hass.config_entries.async_unload_platforms(entry, ["media_player", "button"])
    if unloaded and (trigger := getattr(entry.runtime_data, "virtual_trigger", None)):
        await trigger.stop()
    return unloaded
