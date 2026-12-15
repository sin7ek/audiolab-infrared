from homeassistant.components.switch import SwitchEntity
from .settings import Setting

async def async_setup_entry(hass, entry, async_add_entities):
    if getattr(entry.runtime_data, "virtual_trigger", None):
        async_add_entities([
            TriggerSwitch(entry, "auto_power_on", "Auto power on", True),
            TriggerSwitch(entry, "auto_power_off", "Auto power off", False),
        ])

class TriggerSwitch(Setting, SwitchEntity):
    _attr_icon = "mdi:power"
    @property
    def is_on(self):
        return bool(self.value)

    async def async_turn_on(self, **kwargs):
        self.set_value(True)

    async def async_turn_off(self, **kwargs):
        self.set_value(False)
        if self.key == "auto_power_off":
            self.controller.virtual_trigger.off_since = None
