"""Optional virtual trigger; never switches mains power."""
import asyncio
import ipaddress
import logging
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .trigger_profiles import map_media_state

_LOGGER = logging.getLogger(__name__)

class VirtualTrigger:
    def __init__(self, hass, controller):
        self.hass = hass
        self.controller = controller
        self.data = controller.data
        self.task = None
        self.previous = None
        self.current = None
        self.signal = controller.statistics.signal + '_trigger'
        self.off_since = None

    async def read(self):
        if self.data.get("trigger_source") == "media_player":
            state = self.hass.states.get(self.data.get("trigger_entity", ""))
            return map_media_state(state.state if state else None,
                self.data.get("trigger_profile", "playback"), self.data.get("active_states"))
        if self.data.get("trigger_source") == "entity":
            state = self.hass.states.get(self.data.get("trigger_entity", ""))
            return {"on": True, "off": False}.get(state.state) if state else None
        host = str(ipaddress.IPv4Address(self.data["wiim_host"]))
        session = async_get_clientsession(self.hass, verify_ssl=False)
        async with asyncio.timeout(2):
            async with session.get(
                f"https://{host}/httpapi.asp?command=getTriggeroutStatus",
                allow_redirects=False,
            ) as response:
                response.raise_for_status()
                result = await response.json(content_type=None)
        value = result.get("status")
        return bool(value) if type(value) is int and value in (0, 1) else None

    def publish(self, current):
        if self.current is not current:
            self.current = current
            async_dispatcher_send(self.hass, self.signal)

    async def run(self):
        loop = asyncio.get_running_loop()
        while True:
            try:
                try:
                    current = await self.read()
                except asyncio.CancelledError:
                    raise
                except Exception as exc:
                    current = None
                    _LOGGER.debug("Virtual trigger read failed: %s", exc)
                self.publish(current)
                if current is None:
                    self.previous = None
                    self.off_since = None
                else:
                    previous = self.previous
                    self.previous = current
                    if current:
                        self.off_since = None
                        if previous is False and self.data.get("auto_power_on", True):
                            if self.controller.power is False:
                                await self.controller.set_power(True)
                                self.controller.statistics.automatic_on()
                                _LOGGER.info('Virtual trigger: verified automatic power on')
                            elif self.controller.power is True:
                                self.controller.statistics.avoided()
                    elif previous is True and self.data.get("auto_power_off", False):
                        self.off_since = loop.time()
                    if (not current and self.off_since is not None
                            and self.data.get("auto_power_off", False)
                            and loop.time() - self.off_since >= 60 * self.data.get("off_delay", 20)):
                        self.off_since = None
                        if self.controller.power is True:
                            await self.controller.set_power(False)
                            _LOGGER.info('Virtual trigger: verified automatic power off')
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                self.off_since = None
                _LOGGER.warning("Virtual trigger power action failed: %s", exc)
            await asyncio.sleep(self.data.get("trigger_interval", 1))

    def start(self, entry):
        self.task = entry.async_create_background_task(self.hass, self.run(), "audiolab virtual trigger")

    async def stop(self):
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
            self.task = None
