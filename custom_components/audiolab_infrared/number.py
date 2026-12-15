from homeassistant.components.number import NumberEntity, NumberMode
from .settings import Setting

async def async_setup_entry(hass, entry, async_add_entities):
    entities = []
    if entry.runtime_data.data.get("power_sensor"):
        entities.append(SettingNumber(entry, "verification_timeout", "Power verification timeout", 30, 5, 120, "s"))
    if getattr(entry.runtime_data, "virtual_trigger", None):
        entities.append(SettingNumber(entry, "off_delay", "Power off delay", 20, 0, 120, "min"))
    async_add_entities(entities)

class SettingNumber(Setting, NumberEntity):
    _attr_mode = NumberMode.BOX
    _attr_native_step = 1
    _attr_icon = "mdi:timer-outline"
    def __init__(self, entry, key, name, default, minimum, maximum, unit):
        super().__init__(entry, key, name, default)
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self):
        return self.value

    async def async_set_native_value(self, value):
        if not self.native_min_value <= value <= self.native_max_value:
            raise ValueError("Setting out of range")
        self.set_value(int(value))
