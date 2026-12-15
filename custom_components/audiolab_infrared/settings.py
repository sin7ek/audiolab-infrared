"""Shared configuration entity."""
from homeassistant.const import EntityCategory
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect, async_dispatcher_send
from homeassistant.core import callback

class Setting:
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.CONFIG
    def __init__(self, entry, key, name, default):
        self.entry = entry
        self.controller = entry.runtime_data
        self.key = key
        self.default = default
        self._attr_name = name
        self._attr_unique_id = entry.entry_id + "_" + key
        self._attr_device_info = DeviceInfo(identifiers={("audiolab_infrared", entry.entry_id)}, name="Audiolab 9000A", manufacturer="Audiolab", model="9000A")
        self.signal = self.controller.statistics.signal + "_settings"

    @property
    def value(self):
        return self.controller.data.get(self.key, self.default)

    async def async_added_to_hass(self):
        @callback
        def changed():
            self.async_write_ha_state()
        self.async_on_remove(async_dispatcher_connect(self.hass, self.signal, changed))

    @callback
    def set_value(self, value):
        self.hass.config_entries.async_update_entry(self.entry, options={**self.entry.options, self.key: value})
        self.controller.data[self.key] = value
        async_dispatcher_send(self.hass, self.signal)
