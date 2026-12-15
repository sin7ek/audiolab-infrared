"""Persistent observed statistics, independent of IR control."""
import time
from datetime import datetime, timezone
from homeassistant.helpers.storage import Store
from homeassistant.helpers.event import async_track_time_interval, async_track_state_change_event
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from datetime import timedelta

class Statistics:
    def __init__(self, hass, entry, controller):
        self.hass = hass
        self.signal = f'audiolab_infrared_{entry.entry_id}_statistics'
        self.controller = controller
        self.store = Store(hass, 1, f"audiolab_infrared.{entry.entry_id}.statistics")
        self.values = dict(cycles=0, automatic_on=0, avoided=0, seconds=0.0, last_auto=None)
        self.previous = None
        self.last = time.monotonic()
        self.listeners = []

    async def start(self):
        saved = await self.store.async_load()
        if saved:
            self.values.update(saved)
        self.previous = self.controller.power
        self.last = time.monotonic()
        self.listeners.append(async_track_time_interval(self.hass, self.tick, timedelta(seconds=30)))
        entities = [self.controller.data[key] for key in ("power_sensor", "power_supply_entity") if self.controller.data.get(key)]
        if entities:
            self.listeners.append(async_track_state_change_event(self.hass, entities, self.tick))

    @callback
    def tick(self, event=None):
        now = time.monotonic()
        current = self.controller.power
        if self.previous is True and current is not None:
            self.values["seconds"] += max(0, now - self.last)
        if current is True and self.previous is False:
            self.values["cycles"] += 1
        if current is not None:
            self.previous = current
        else:
            self.previous = None
        self.last = now
        self.save()

    @callback
    def save(self):
        self.store.async_delay_save(lambda: dict(self.values), 10)
        async_dispatcher_send(self.hass, self.signal)

    def automatic_on(self):
        self.values["automatic_on"] += 1
        self.values["last_auto"] = datetime.now(timezone.utc).isoformat()
        self.save()

    def avoided(self):
        self.values["avoided"] += 1
        self.save()

    async def stop(self):
        for unsubscribe in self.listeners:
            unsubscribe()
        self.listeners.clear()
        self.tick()
        await self.store.async_save(dict(self.values))
