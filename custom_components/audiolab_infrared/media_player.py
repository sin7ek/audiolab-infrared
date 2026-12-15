from homeassistant.components.media_player import MediaPlayerEntity, MediaPlayerEntityFeature, MediaPlayerDeviceClass, MediaPlayerState
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.core import callback

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AudiolabReceiver(entry)])

class AudiolabReceiver(MediaPlayerEntity):
    _attr_device_class = MediaPlayerDeviceClass.RECEIVER
    _attr_has_entity_name = True
    _attr_name = None
    _attr_should_poll = False

    def __init__(self, entry):
        self.controller = entry.runtime_data
        self._attr_unique_id = entry.entry_id + '_receiver'
        self._attr_device_info = DeviceInfo(identifiers={('audiolab_infrared', entry.entry_id)}, name='Audiolab 9000A', manufacturer='Audiolab', model='9000A')
        self._attr_supported_features = MediaPlayerEntityFeature.VOLUME_STEP
        if self.controller.data.get('power_sensor'):
            self._attr_supported_features |= MediaPlayerEntityFeature.TURN_ON | MediaPlayerEntityFeature.TURN_OFF

    @property
    def available(self):
        return self.controller.available

    @property
    def state(self):
        power = self.controller.power
        return None if power is None else MediaPlayerState.ON if power else MediaPlayerState.OFF

    async def async_added_to_hass(self):
        entities = [self.controller.data['remote']]
        for key in ('power_sensor', 'power_supply_entity'):
            if sensor := self.controller.data.get(key):
                entities.append(sensor)
        @callback
        def changed(event):
            self.async_write_ha_state()
        self.async_on_remove(async_track_state_change_event(self.hass, entities, changed))

    async def async_volume_up(self):
        await self.controller.send('volume_up')

    async def async_volume_down(self):
        await self.controller.send('volume_down')

    async def async_turn_on(self):
        await self.controller.set_power(True)

    async def async_turn_off(self):
        await self.controller.set_power(False)
