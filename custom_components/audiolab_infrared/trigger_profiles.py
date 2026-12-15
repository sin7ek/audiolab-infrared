"""Conservative media-player trigger state mapping."""
KNOWN = frozenset(("playing", "buffering", "paused", "idle", "on", "off", "standby"))
PROFILES = {
    "playback": frozenset(("playing", "buffering")),
    "power": frozenset(("playing", "buffering", "paused", "idle", "on")),
}

def map_media_state(state, profile="playback", active_states=None):
    if state not in KNOWN:
        return None
    if profile == "custom":
        active = frozenset(active_states or ())
    else:
        active = PROFILES.get(profile)
    if not active:
        return None
    return state in active
