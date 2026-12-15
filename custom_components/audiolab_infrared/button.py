from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.core import callback
from .codes import CODES

ICONS = {
    "power_toggle": "mdi:power",
    "power_on": "mdi:power-on",
    "power_off": "mdi:power-off",
    "mute": "mdi:volume-mute",
    "volume_up": "mdi:volume-plus",
    "volume_down": "mdi:volume-minus",
    "source_up": "mdi:chevron-up",
    "source_down": "mdi:chevron-down",
    "skip_back": "mdi:skip-previous",
    "skip_forward": "mdi:skip-next",
    "play_pause": "mdi:play-pause",
    "display": "mdi:monitor",
    "back": "mdi:arrow-left",
    "mode": "mdi:tune",
    "menu": "mdi:menu",
}

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([IRButton(entry, command) for command in (*CODES, 'power_on', 'power_off')])

class IRButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    def __init__(self, entry, command):
        self.controller = entry.runtime_data
        self.command = command
        self._attr_icon = ICONS[command]
        self._attr_name = command.replace('_', ' ').capitalize()
        self._attr_unique_id = entry.entry_id + '_' + command
        self._attr_device_info = DeviceInfo(identifiers={('audiolab_infrared', entry.entry_id)}, name='Audiolab 9000A', manufacturer='Audiolab', model='9000A')
    @property
    def available(self):
        if self.command in ('power_on', 'power_off', 'power_toggle') and self.controller.data.get('power_supply_entity') and self.controller.supply is not True:
            return False
        return self.controller.available and (self.command not in ('power_on', 'power_off') or self.controller.power is not None)
    async def async_added_to_hass(self):
        @callback
        def changed(event):
            self.async_write_ha_state()
        entities = [self.controller.data['remote']]
        if self.command in ('power_on', 'power_off') and (sensor := self.controller.data.get('power_sensor')):
            entities.append(sensor)
        if self.command in ('power_on', 'power_off', 'power_toggle') and (supply := self.controller.data.get('power_supply_entity')):
            entities.append(supply)
        self.async_on_remove(async_track_state_change_event(self.hass, entities, changed))
    async def async_press(self):
        if self.command in ('power_on', 'power_off'):
            await self.controller.set_power(self.command == 'power_on')
        else:
            await self.controller.send(self.command)
