# Audiolab Infrared

Small experimental Home Assistant integration for the Audiolab 9000A using BroadLink IR. Receiver control only; no audio streaming.

## Installation
On Home Assistant 2026.11 and later, open Settings > Marketplace and add this repository as a custom Integration repository (the GitHub repository must be public). On older versions, use HACS. The hacs.json metadata filename is intentionally retained for Marketplace compatibility. For private testing, copy custom_components/audiolab_infrared into /config/custom_components/. Restart HA, then add Audiolab Infrared under Devices & services.

Select the BroadLink remote. Existing learned commands under device Audiolab 9000A are recommended. Power always uses bundled single-frame captures, alternating variants between actions and sending each twice with a 0.1 second delay, regardless of learned mode. Other commands use learned codes when enabled. Disable learned mode to try the other bundled captures, which still require hardware validation.

Optional power sensor: choose a sensor in watts and a threshold between measured standby and idle consumption. Without a sensor, power state is unknown; use the manual power toggle button. With a sensor, guarded on/off checks state before sending and waits up to 30 seconds; no blind retries. Mute and source steps are buttons because actual states are unknown. No absolute volume, direct source selection, streaming or automatic shutdown.

## Validation
All 13 named IR functions were tested on the owner's hardware using alternate codes. Installation in HA was confirmed. Both raw power variants passed individual on/off tests with two repeats at 0.1 seconds. Repeated alternating operation through v0.1.2 still needs validation. No discrete codes are claimed.

## Changing settings
Open Settings > Devices & services > Audiolab Infrared > Configure. Change or clear the power sensor, adjust the threshold, or change learned-code mode. Saving reloads only this integration; existing entity IDs remain unchanged. Changing Python versions still requires a Core restart. The BroadLink selection remains fixed for the existing entry.

## Power buttons
Power On and Power Off are guarded by the optional power sensor and are unavailable without a valid reading. They use the existing verified-toggle path, not discrete IR codes. Power Toggle remains available independently. All IR buttons have individual Material Design icons.

This is an unofficial community integration, not affiliated with Audiolab.
