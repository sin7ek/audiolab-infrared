# Audiolab Infrared

Small experimental Home Assistant integration for the Audiolab 9000A using BroadLink IR. Receiver control only; no audio streaming.

## Installation
On Home Assistant 2026.11 and later, open Settings > Marketplace and add this repository as a custom Integration repository (the GitHub repository must be public). On older versions, use HACS. The hacs.json metadata filename is intentionally retained for Marketplace compatibility. For private testing, copy custom_components/audiolab_infrared into /config/custom_components/. Restart HA, then add Audiolab Infrared under Devices & services.

Select the BroadLink remote. Existing learned commands under device Audiolab 9000A are recommended. Power always uses bundled single-frame captures, alternating variants between actions and sending each twice with a 0.1 second delay, regardless of learned mode. Other commands use learned codes when enabled. Disable learned mode to try the other bundled captures, which still require hardware validation.

Optional power sensor: choose a sensor in watts and a threshold between measured standby and idle consumption. Without a sensor, power state is unknown; use the manual power toggle button. With a sensor, guarded on/off checks state before sending and waits up to 30 seconds; no blind retries. Mute and source steps are buttons because actual states are unknown. No absolute volume, direct source selection or streaming.

## Validation
All 13 named IR functions were tested on the owner's hardware using alternate codes. Installation in HA was confirmed. Both raw power variants passed individual on/off tests with two repeats at 0.1 seconds. Repeated alternating operation through v0.1.2 still needs validation. No discrete codes are claimed.

## Changing settings
Open Settings > Devices & services > Audiolab Infrared > Configure. Change or clear the power sensor, adjust the threshold, or change learned-code mode. Saving reloads only this integration; existing entity IDs remain unchanged. Changing Python versions still requires a Core restart. The BroadLink selection remains fixed for the existing entry.

## Power buttons
Power On and Power Off are guarded by the optional power sensor and are unavailable without a valid reading. They use the existing verified-toggle path, not discrete IR codes. Power Toggle remains available independently. All IR buttons have individual Material Design icons.

This is an unofficial community integration, not affiliated with Audiolab.

## Virtual 12V Trigger (optional)
Configure after installation via Devices & services > Audiolab Infrared > Configure. Select a power sensor (W), a threshold between standby and active consumption, and a virtual trigger source: WiiM IPv4 address (local HTTPS API, self-signed certificate accepted) or a Home Assistant switch/binary sensor/input boolean. Polling defaults to 1 second. Automatic power on defaults to enabled when a source is selected; automatic power off defaults to disabled. The optional off delay defaults to 20 minutes. Leave automatic power off disabled when using the amplifier's own audio-sensing standby or other physical inputs. Keep the metering plug powered and disconnect the physical trigger cable before testing virtual control. The first valid trigger reading after setup or an outage establishes a baseline without sending IR. Only subsequent valid edges can initiate control. Invalid readings never cause a blind toggle; failed verification is not retried automatically. The integration does not detect physical input changes. Do not enable automatic power off if another input might be in use.

## Diagnostics and statistics (0.2.1)
Diagnostic sensors show trigger state/connectivity, amplifier watts, observed off-to-on transitions, observed operating hours, automatic power-on count and last verified automatic power-on. Estimated avoided cycles counts valid rising trigger edges with automatic power-on enabled while the amplifier is already on; it is a proxy, not a measured physical counterfactual. Statistics are stored per config entry and exclude HA downtime. Unknown readings may result in missed transitions. Since 0.2.2, diagnostic updates are event-driven (operating time updates every 30 seconds). The owner verified the 0.2.0 automatic wake, pause/resume, native standby, subsequent wake and HA restart in standby and playing; 0.2.1 diagnostics require separate validation.

## 0.2.2
Live configuration entities allow changing auto power on/off, off delay and verification timeout (5–120 seconds). Changes are persisted in the config entry. Enabling auto-off while already idle does not start a timer until the next falling trigger edge. Auto-off remains disabled by default; no blind retries. Power reporting speed depends on the underlying meter. English entity names are retained.

## Power-monitoring smart plug configuration (0.2.3)
Keep the smart plug relay on. Set power-on behaviour to **On** (restore power after a mains outage), disable automatic shut-off and avoid external relay switching automations. Previous state is acceptable if the relay was on before the outage. Audiolab Infrared never switches the mains relay; amplifier control is via IR only.

Optionally select the plug's switch entity as **Power supply switch** in integration options. The event-driven **Power supply status** diagnostic reflects the reported relay state, not measured mains voltage. If the relay is off, unavailable or unknown, amplifier power is unknown and power toggles are blocked, including manual raw toggle commands. No automatic catch-up or retry occurs when supply returns; a new trigger edge or explicit guarded command is required. Existing installations without this option retain their previous behaviour. Slow meter reporting may require a longer verification timeout. A relay reporting on does not guarantee that the amplifier is physically connected or powered.
