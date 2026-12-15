import ipaddress
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

def trigger_schema(current):
    return {
        vol.Required("trigger_source", default=current.get("trigger_source", "disabled")): selector.SelectSelector(selector.SelectSelectorConfig(options=["disabled", "wiim", "entity", "media_player"], translation_key="trigger_source")),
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
            vol.Required("remote"): selector.EntitySelector(selector.EntitySelectorConfig(filter=[{"domain":"remote","integration":"broadlink"},{"domain":"infrared","device_class":"emitter"}])),
            vol.Required("learned_codes", default=True): bool,
            vol.Optional("power_sensor"): selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Optional("power_supply_entity"): selector.EntitySelector(selector.EntitySelectorConfig(domain="switch")),
            vol.Required("threshold", default=5): selector.NumberSelector(selector.NumberSelectorConfig(min=0.1,max=100,step=0.1,unit_of_measurement="W",mode="box")),
        }))


class AudiolabOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        errors = {}
        if user_input is not None:
            self.pending = {**user_input, "power_sensor": user_input.get("power_sensor"), "power_supply_entity": user_input.get("power_supply_entity")}
            if user_input["on_threshold"] < user_input["threshold"]:
                errors = {"on_threshold": "invalid_threshold"}
            elif user_input["trigger_source"] != "disabled" and not self.pending["power_sensor"]:
                errors = {"base": "power_sensor_required"}
            elif user_input["trigger_source"] == "disabled":
                return self.async_create_entry(data={**self.pending, "wiim_host": None, "trigger_entity": None})
            else:
                return await self.async_step_source()
        current = {**current, **(user_input or {})}
        schema = vol.Schema({
            **trigger_schema(current),
            vol.Required("verification_timeout", default=current.get("verification_timeout", 30)): selector.NumberSelector(selector.NumberSelectorConfig(min=5, max=120, step=1, unit_of_measurement="s", mode="box")),
            vol.Required("on_threshold", default=current.get("on_threshold", max(15, current.get("threshold", 5)))): selector.NumberSelector(selector.NumberSelectorConfig(min=0.1, max=200, step=0.1, unit_of_measurement="W", mode="box")),
            vol.Optional("power_supply_entity"): selector.EntitySelector(selector.EntitySelectorConfig(domain="switch")),
            vol.Optional("power_sensor"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor", device_class="power")
            ),
            vol.Required("threshold", default=current.get("threshold", 5)): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0.1, max=100, step=0.1, unit_of_measurement="W", mode="box")
            ),
            vol.Required("learned_codes", default=current.get("learned_codes", True)): bool,
            vol.Required("ir_modulation", default=current.get("ir_modulation", 38000)): selector.NumberSelector(selector.NumberSelectorConfig(min=30000,max=60000,step=1000,unit_of_measurement="Hz",mode="box")),
        })
        suggested = {key: current[key] for key in ("power_sensor", "power_supply_entity") if current.get(key)}
        return self.async_show_form(
            step_id="init",
            errors=errors,
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
        )

    async def async_step_source(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        source = self.pending["trigger_source"]
        key = "wiim_host" if source == "wiim" else "trigger_entity"
        errors = {}
        if user_input is not None:
            data = {**self.pending, "wiim_host": None, "trigger_entity": None, **user_input}
            if source == "media_player" and data.get("trigger_profile") == "custom":
                self.pending = data
                return await self.async_step_custom()
            errors = validate_trigger(data)
            if not errors:
                return self.async_create_entry(data=data)
        field = str if source == "wiim" else selector.EntitySelector(
            selector.EntitySelectorConfig(domain=["media_player"] if source == "media_player" else ["switch", "binary_sensor", "input_boolean"])
        )
        fields = {vol.Required(key): field}
        if source == "media_player":
            fields[vol.Required("trigger_profile", default=current.get("trigger_profile", "playback"))] = selector.SelectSelector(selector.SelectSelectorConfig(options=["playback", "power", "custom"], translation_key="trigger_profile"))
        schema = vol.Schema(fields)
        suggested = {key: (user_input or {}).get(key, current.get(key))} if (user_input or {}).get(key, current.get(key)) else {}
        return self.async_show_form(step_id="source", errors=errors,
            data_schema=self.add_suggested_values_to_schema(schema, suggested))

    async def async_step_custom(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        if user_input and user_input.get("active_states"):
            return self.async_create_entry(data={**self.pending, **user_input})
        schema = vol.Schema({
            vol.Required("active_states", default=current.get("active_states", ["playing", "buffering"])): selector.SelectSelector(
                selector.SelectSelectorConfig(options=["playing", "buffering", "paused", "idle", "on", "off", "standby"], multiple=True))
        })
        return self.async_show_form(step_id="custom", data_schema=schema,
            errors={"active_states": "active_states_required"} if user_input is not None else {})
