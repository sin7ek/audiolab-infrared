import asyncio
import math
from homeassistant.exceptions import HomeAssistantError
from .codes import CODES

class Controller:
    def __init__(self, hass, data):
        self.hass = hass
        self.data = data
        self.lock = asyncio.Lock()
        self.next_variant = {}

    @property
    def available(self):
        state = self.hass.states.get(self.data['remote'])
        return state is not None and state.state not in ('unknown', 'unavailable')

    @property
    def power(self):
        sensor = self.data.get('power_sensor')
        state = self.hass.states.get(sensor) if sensor else None
        if state is None:
            return None
        try:
            watts = float(state.state)
            if not math.isfinite(watts) or state.attributes.get('unit_of_measurement') != 'W':
                return None
            if watts < 0:
                return None
            threshold = self.data['threshold']
            on_threshold = self.data.get('on_threshold', threshold)
            if watts >= on_threshold:
                return True
            if watts < threshold:
                return False
            return None
        except (ValueError, TypeError):
            return None

    async def _send(self, command):
        if not self.available:
            raise HomeAssistantError('BroadLink unavailable')
        data = {'entity_id': self.data['remote']}
        raw = command == 'power_toggle' or not self.data.get('learned_codes', True)
        if not raw:
            data.update(device='Audiolab 9000A', command=command)
        else:
            index = self.next_variant.get(command, 0)
            data['command'] = 'b64:' + CODES[command][index]
        if command == 'power_toggle':
            data.update(num_repeats=2, delay_secs=0.1)
        await self.hass.services.async_call('remote', 'send_command', data, blocking=True)
        if raw:
            self.next_variant[command] = 1 - index

    async def send(self, command):
        async with self.lock:
            await self._send(command)

    async def set_power(self, desired):
        async with self.lock:
            if self.power is None:
                raise HomeAssistantError('Power status unknown; refusing blind toggle')
            if self.power == desired:
                return
            await self._send('power_toggle')
            for _ in range(int(self.data.get('verification_timeout', 30))):
                await asyncio.sleep(1)
                if self.power == desired:
                    return
            raise HomeAssistantError('Power change not verified; no automatic retry')
