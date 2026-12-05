import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

class AudiolabConfigFlow(config_entries.ConfigFlow, domain="audiolab_infrared"):
    VERSION = 1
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
