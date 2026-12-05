from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.core import callback
from .codes import CODES

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([IRButton(entry, command) for command in CODES])

class IRButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    def __init__(self, entry, command):
        self.controller = entry.runtime_data
        self.command = command
        self._attr_name = command.replace('_', ' ').capitalize()
        self._attr_unique_id = entry.entry_id + '_' + command
        self._attr_device_info = DeviceInfo(identifiers={('audiolab_infrared', entry.entry_id)}, name='Audiolab 9000A', manufacturer='Audiolab', model='9000A')
    @property
    def available(self):
        return self.controller.available
    async def async_added_to_hass(self):
        @callback
        def changed(event):
            self.async_write_ha_state()
        self.async_on_remove(async_track_state_change_event(self.hass, [self.controller.data['remote']], changed))
    async def async_press(self):
        await self.controller.send(self.command)
