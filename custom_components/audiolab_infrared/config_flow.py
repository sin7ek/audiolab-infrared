import ipaddress
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

def trigger_schema(current):
    return {
        vol.Required("trigger_source", default=current.get("trigger_source", "disabled")): selector.SelectSelector(selector.SelectSelectorConfig(options=["disabled", "wiim", "entity"], translation_key="trigger_source")),
        vol.Optional("wiim_host"): str,
        vol.Optional("trigger_entity"): selector.EntitySelector(selector.EntitySelectorConfig(domain=["switch", "binary_sensor", "input_boolean"])),
        vol.Required("trigger_interval", default=current.get("trigger_interval", 1)): selector.NumberSelector(selector.NumberSelectorConfig(min=1, max=60, step=1, unit_of_measurement="s", mode="box")),
        vol.Required("auto_power_on", default=current.get("auto_power_on", True)): bool,
        vol.Required("auto_power_off", default=current.get("auto_power_off", False)): bool,
        vol.Required("off_delay", default=current.get("off_delay", 20)): selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=120, step=1, unit_of_measurement="min", mode="box")),
    }

def validate_trigger(data):
    if data.get("on_threshold", data["threshold"]) < data["threshold"]:
        return {"on_threshold": "invalid_threshold"}
    source = data.get("trigger_source", "disabled")
    if source == "disabled":
        return {}
    if not data.get("power_sensor"):
        return {"base": "power_sensor_required"}
    if source == "wiim":
        try:
            ipaddress.IPv4Address(data.get("wiim_host", ""))
        except (ValueError, TypeError):
            return {"wiim_host": "invalid_ip"}
    elif not data.get("trigger_entity"):
        return {"trigger_entity": "trigger_entity_required"}
    return {}

class AudiolabConfigFlow(config_entries.ConfigFlow, domain="audiolab_infrared"):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return AudiolabOptionsFlow()

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id(user_input["remote"])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="Audiolab 9000A", data=user_input)
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required("remote"): selector.EntitySelector(selector.EntitySelectorConfig(domain="remote", integration="broadlink")),
            vol.Required("learned_codes", default=True): bool,
            vol.Optional("power_sensor"): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Required("threshold", default=5): selector.NumberSelector(selector.NumberSelectorConfig(min=0.1,max=100,step=0.1,unit_of_measurement="W",mode="box")),
        }))


class AudiolabOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        errors = validate_trigger(user_input) if user_input is not None else {}
        if user_input is not None and not errors:
            # Explicitly override the original sensor if the optional field is cleared.
            return self.async_create_entry(data={
                **user_input,
                "wiim_host": user_input.get("wiim_host"),
                "trigger_entity": user_input.get("trigger_entity"),
                "power_sensor": user_input.get("power_sensor"),
                "threshold": user_input["threshold"],
                "learned_codes": user_input["learned_codes"],
            })
        current = {**current, **(user_input or {})}
        schema = vol.Schema({
            **trigger_schema(current),
            vol.Required("verification_timeout", default=current.get("verification_timeout", 30)): selector.NumberSelector(selector.NumberSelectorConfig(min=5, max=120, step=1, unit_of_measurement="s", mode="box")),
            vol.Required("on_threshold", default=current.get("on_threshold", max(15, current.get("threshold", 5)))): selector.NumberSelector(selector.NumberSelectorConfig(min=0.1, max=200, step=0.1, unit_of_measurement="W", mode="box")),
            vol.Optional("power_sensor"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor", device_class="power")
            ),
            vol.Required("threshold", default=current.get("threshold", 5)): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0.1, max=100, step=0.1, unit_of_measurement="W", mode="box")
            ),
            vol.Required("learned_codes", default=current.get("learned_codes", True)): bool,
        })
        suggested = {key: current[key] for key in ("power_sensor", "wiim_host", "trigger_entity") if current.get(key)}
        return self.async_show_form(
            step_id="init",
            errors=errors,
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
        )
