"""Decode captured BroadLink IR packets into signed microsecond timings."""
import base64

def decode_packet(encoded):
    packet = base64.b64decode(encoded, validate=True)
    if len(packet) < 7 or packet[0] != 0x26:
        raise ValueError("Not a BroadLink IR packet")
    size = int.from_bytes(packet[2:4], "little")
    # Some captured packets include the end marker outside the declared length.
    payload = packet[4:]
    if len(payload) < size or not payload.endswith(b"\x00\x0d\x05"):
        raise ValueError("Truncated or unsupported IR packet")
    payload = payload[:-3]
    ticks = []
    pos = 0
    while pos < len(payload):
        tick = payload[pos]
        pos += 1
        if tick == 0:
            if pos + 2 > len(payload):
                raise ValueError("Truncated extended timing")
            tick = int.from_bytes(payload[pos:pos+2], "big")
            pos += 2
        if not tick:
            raise ValueError("Zero timing")
        ticks.append(tick)
    if not ticks:
        raise ValueError("Empty signal")
    return [round(tick * 269 / 8192 * 1000) * (1 if i % 2 == 0 else -1)
            for i, tick in enumerate(ticks)]

def command_timings(encoded, repeat=False):
    timings = decode_packet(encoded)
    if not repeat:
        return timings
    # Preserve the measured legacy double-transmission interval.
    if timings[-1] > 0:
        return timings + [-100000] + timings
    return timings[:-1] + [timings[-1] - 100000] + timings
