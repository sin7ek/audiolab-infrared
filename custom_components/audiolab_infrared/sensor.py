"""Diagnostic sensors for Audiolab Infrared."""
from datetime import datetime
import math
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.dispatcher import async_dispatcher_connect

async def async_setup_entry(hass, entry, async_add_entities):
    controller = entry.runtime_data
    keys = []
    if controller.data.get("power_sensor"):
        keys += ["watts", "cycles", "seconds"]
    if getattr(controller, "virtual_trigger", None):
        keys += ["automatic_on", "avoided", "last_auto"]
    async_add_entities([Diagnostic(entry, key) for key in keys])

class Diagnostic(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    def __init__(self, entry, key):
        self.controller = entry.runtime_data
        self.key = key
        self._attr_unique_id = entry.entry_id + "_" + key
        self._attr_device_info = DeviceInfo(identifiers={("audiolab_infrared", entry.entry_id)}, name="Audiolab 9000A", manufacturer="Audiolab", model="9000A")
        self._attr_name = {"watts":"Amplifier power", "cycles":"Observed power on cycles", "seconds":"Operating time", "automatic_on":"Automatic power on count", "avoided":"Estimated power cycles avoided", "last_auto":"Last automatic power on"}[key]
        self._attr_icon = {"cycles":"mdi:counter", "automatic_on":"mdi:power-cycle", "avoided":"mdi:shield-check-outline"}.get(key)
        if key == "watts":
            self._attr_device_class = SensorDeviceClass.POWER
            self._attr_native_unit_of_measurement = "W"
            self._attr_state_class = SensorStateClass.MEASUREMENT
        elif key == "seconds":
            self._attr_device_class = SensorDeviceClass.DURATION
            self._attr_native_unit_of_measurement = "h"
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        elif key == "last_auto":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        else:
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING

    async def async_added_to_hass(self):
        @callback
        def changed(*args):
            self.async_write_ha_state()
        if self.key == "watts":
            self.async_on_remove(async_track_state_change_event(self.hass, [self.controller.data["power_sensor"]], changed))
        else:
            self.async_on_remove(async_dispatcher_connect(self.hass, self.controller.statistics.signal, changed))

    @property
    def native_value(self):
        if self.key == "watts":
            state = self.hass.states.get(self.controller.data["power_sensor"])
            try:
                value = float(state.state)
                return value if math.isfinite(value) and value >= 0 and state.attributes.get("unit_of_measurement") == "W" else None
            except (AttributeError, ValueError, TypeError):
                return None
        value = self.controller.statistics.values[self.key]
        if self.key == "seconds":
            return round(value / 3600, 3)
        if self.key == "last_auto":
            return datetime.fromisoformat(value) if value else None
        return value
