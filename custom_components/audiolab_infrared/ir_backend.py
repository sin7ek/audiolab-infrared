"""Native HA emitter transport; no dependency on BroadLink hardware."""
from .ir_timings import decode_packet

async def send_native(hass, entity, encoded, repeat=False, modulation=38000):
    from homeassistant.components.infrared import async_send_command
    from infrared_protocols.commands import Command
    import asyncio

    class RawCommand(Command):
        def __init__(self):
            super().__init__(modulation=modulation, repeat_count=0)
        def get_raw_timings(self):
            return list(timings)

    timings = decode_packet(encoded)
    await async_send_command(hass, entity, RawCommand())
    if repeat:
        await asyncio.sleep(0.1)
        await async_send_command(hass, entity, RawCommand())
