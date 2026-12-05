# Changelog

## 0.1.4
- Add sensor-guarded Power On and Power Off buttons; retain Power Toggle.
- Assign individual MDI icons to all 15 buttons.
- Keep existing entity IDs and IR transmission behavior.

## 0.1.3
- Add an options flow with automatic integration-only reload.
- Change or remove the power sensor and adjust the threshold after installation.
- Change learned-code mode without removing the integration.
- Add Dutch configuration translations.

## 0.1.2
- Use both tested single-frame power captures with two repeats and 0.1 second delay.
- Alternate power variants between actions independently of learned mode.
- Preserve sensor verification and avoid blind retries.
- Leave all other IR commands unchanged.

## 0.1.1
- Replace unreliable power captures with the tested power_test pair.
- Route learned power commands to power_test.
- Keep sensor-guarded on/off; no discrete ON/OFF or blind retries.

## 0.1.0
- Initial receiver integration and IR buttons.
