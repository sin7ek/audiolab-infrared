"""Virtual trigger diagnostics."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.const import EntityCategory

async def async_setup_entry(hass, entry, async_add_entities):
    if getattr(entry.runtime_data, "virtual_trigger", None):
        async_add_entities([TriggerDiagnostic(entry, key) for key in ("trigger", "connected")])

class TriggerDiagnostic(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    def __init__(self, entry, key):
        self.trigger = entry.runtime_data.virtual_trigger
        self.key = key
        self._attr_unique_id = entry.entry_id + "_" + key
        self._attr_name = "Virtual trigger status" if key == "trigger" else "Virtual trigger connected"
        self._attr_device_info = DeviceInfo(identifiers={("audiolab_infrared", entry.entry_id)}, name="Audiolab 9000A", manufacturer="Audiolab", model="9000A")
        if key == "connected":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    @property
    def available(self):
        return self.key == "connected" or self.trigger.current is not None
    @property
    def is_on(self):
        return self.trigger.current is not None if self.key == "connected" else self.trigger.current
