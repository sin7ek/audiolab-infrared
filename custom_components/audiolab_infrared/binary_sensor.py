"""Virtual trigger diagnostics."""
from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.const import EntityCategory
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.core import callback

async def async_setup_entry(hass, entry, async_add_entities):
    if getattr(entry.runtime_data, "virtual_trigger", None):
        async_add_entities([TriggerDiagnostic(entry, key) for key in ("trigger", "connected")])

class TriggerDiagnostic(BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    def __init__(self, entry, key):
        self.trigger = entry.runtime_data.virtual_trigger
        self.key = key
        self._attr_unique_id = entry.entry_id + "_" + key
        self._attr_name = "Virtual trigger status" if key == "trigger" else "Virtual trigger connected"
        self._attr_device_info = DeviceInfo(identifiers={("audiolab_infrared", entry.entry_id)}, name="Audiolab 9000A", manufacturer="Audiolab", model="9000A")
        if key == "connected":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    async def async_added_to_hass(self):
        @callback
        def changed():
            self.async_write_ha_state()
        self.async_on_remove(async_dispatcher_connect(self.hass, self.trigger.signal, changed))

    @property
    def available(self):
        return self.key == "connected" or self.trigger.current is not None
    @property
    def is_on(self):
        return self.trigger.current is not None if self.key == "connected" else self.trigger.current
