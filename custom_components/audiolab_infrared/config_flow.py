import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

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
        if user_input is not None:
            # Explicitly override the original sensor if the optional field is cleared.
            return self.async_create_entry(data={
                "power_sensor": user_input.get("power_sensor"),
                "threshold": user_input["threshold"],
                "learned_codes": user_input["learned_codes"],
            })
        schema = vol.Schema({
            vol.Optional("power_sensor"): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor", device_class="power")
            ),
            vol.Required("threshold", default=current.get("threshold", 5)): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0.1, max=100, step=0.1, unit_of_measurement="W", mode="box")
            ),
            vol.Required("learned_codes", default=current.get("learned_codes", True)): bool,
        })
        suggested = {"power_sensor": current["power_sensor"]} if current.get("power_sensor") else {}
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
        )
