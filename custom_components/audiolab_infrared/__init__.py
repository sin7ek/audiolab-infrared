"""Audiolab infrared control."""
from .controller import Controller
from .virtual_trigger import VirtualTrigger
from .statistics import Statistics

PLATFORMS = ["media_player", "button", "sensor", "binary_sensor", "switch", "number"]

async def async_setup_entry(hass, entry):
    controller = entry.runtime_data = Controller(hass, {**entry.data, **entry.options})
    controller.statistics = Statistics(hass, entry, controller)
    await controller.statistics.start()
    if controller.data.get("trigger_source", "disabled") != "disabled":
        controller.virtual_trigger = VirtualTrigger(hass, controller)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if trigger := getattr(controller, "virtual_trigger", None):
        trigger.start(entry)
    return True

async def async_unload_entry(hass, entry):
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        if trigger := getattr(entry.runtime_data, "virtual_trigger", None):
            await trigger.stop()
        await entry.runtime_data.statistics.stop()
    return unloaded
