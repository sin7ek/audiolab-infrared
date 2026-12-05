# Audiolab Infrared

Small experimental Home Assistant integration for the Audiolab 9000A using BroadLink IR. Receiver control only; no audio streaming.

## Installation
On Home Assistant 2026.11 and later, open Settings > Marketplace and add this repository as a custom Integration repository (the GitHub repository must be public). On older versions, use HACS. The hacs.json metadata filename is intentionally retained for Marketplace compatibility. For private testing, copy custom_components/audiolab_infrared into /config/custom_components/. Restart HA, then add Audiolab Infrared under Devices & services.

Select the BroadLink remote. Existing learned commands under device Audiolab 9000A are recommended. In learned mode, power uses the more reliable command named `power_test` (learn with `alternative: true`); other command names are unchanged. Disable learned mode to try bundled captures. Individual raw power captures have been tested, but reliable repeated transmission and the other raw commands still require hardware validation.

Optional power sensor: choose a sensor in watts and a threshold between measured standby and idle consumption. Without a sensor, power state is unknown; use the manual power toggle button. With a sensor, guarded on/off checks state before sending and waits up to 30 seconds; no blind retries. Mute and source steps are buttons because actual states are unknown. No absolute volume, direct source selection, streaming or automatic shutdown.

## Validation
All 13 named IR functions were tested on the owner's hardware using alternate codes. Installation in HA was confirmed. Power reliability in v0.1.1 still needs verification. No discrete codes are claimed.
