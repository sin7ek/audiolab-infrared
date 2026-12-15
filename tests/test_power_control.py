"""Guarded power-control regression tests, no Home Assistant runtime needed."""
import asyncio
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "audiolab_infrared"

class HomeAssistantError(Exception):
    pass

def load_controller():
    pkg = types.ModuleType("test_audiolab")
    pkg.__path__ = [str(ROOT)]
    errors = types.ModuleType("homeassistant.exceptions")
    errors.HomeAssistantError = HomeAssistantError
    with patch.dict(sys.modules, {"test_audiolab": pkg, "homeassistant.exceptions": errors}):
        spec = importlib.util.spec_from_file_location("test_audiolab.controller", ROOT / "controller.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.Controller

Controller = load_controller()

class Tests(unittest.IsolatedAsyncioTestCase):
    def controller(self, watts):
        state = types.SimpleNamespace(state=str(watts), attributes={"unit_of_measurement":"W"})
        hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda _: state))
        controller = Controller(hass, {"remote":"remote.test", "power_sensor":"sensor.test", "threshold":5, "on_threshold":15, "verification_timeout":5})
        controller._send = AsyncMock()
        return controller, state

    async def test_no_toggle_when_already_on(self):
        controller, _ = self.controller(35)
        await controller.set_power(True)
        controller._send.assert_not_awaited()

    async def test_unknown_blocks_toggle(self):
        for watts in (10, "unavailable", -1, "nan"):
            controller, _ = self.controller(watts)
            with self.assertRaises(HomeAssistantError):
                await controller.set_power(True)
            controller._send.assert_not_awaited()

    async def test_verified_single_toggle(self):
        controller, state = self.controller(0.4)
        async def send(command):
            state.state = "35"
        controller._send.side_effect = send
        with patch("asyncio.sleep", new=AsyncMock()):
            await controller.set_power(True)
        controller._send.assert_awaited_once_with("power_toggle")

    async def test_timeout_no_retry(self):
        controller, _ = self.controller(0.4)
        with patch("asyncio.sleep", new=AsyncMock()):
            with self.assertRaises(HomeAssistantError):
                await controller.set_power(True)
        controller._send.assert_awaited_once_with("power_toggle")

    async def test_supply_off_or_unknown_blocks_toggle(self):
        for relay in ("off", "unknown", "unavailable", None):
            controller, meter = self.controller(0)
            controller.data["power_supply_entity"] = "switch.plug"
            controller.hass.states.get = lambda entity: (
                (types.SimpleNamespace(state=relay) if relay is not None else None)
                if entity == "switch.plug" else meter
            )
            self.assertIsNone(controller.power)
            with self.assertRaises(HomeAssistantError):
                await controller.set_power(True)
            controller._send.assert_not_awaited()

    async def test_supply_on_preserves_power_feedback(self):
        controller, meter = self.controller(0.4)
        controller.data["power_supply_entity"] = "switch.plug"
        controller.hass.states.get = lambda entity: (
            types.SimpleNamespace(state="on") if entity == "switch.plug" else meter
        )
        self.assertIs(controller.power, False)
        meter.state = "35"
        self.assertIs(controller.power, True)
