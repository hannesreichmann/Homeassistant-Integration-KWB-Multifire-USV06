import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import callback
from pymodbus.client import ModbusTcpClient
from .const import DOMAIN, DEFAULT_PORT, DEFAULT_UNIT, CONF_UNIT_ID, CONF_REGISTER_OFFSET, CONF_SCAN_INTERVAL

class KWBConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            host = user_input[CONF_HOST]
            port = user_input[CONF_PORT]
            unit = user_input[CONF_UNIT_ID]
            def test():
                client = ModbusTcpClient(host, port=port, timeout=3)
                try:
                    if not client.connect(): return False
                    # First documented Comfort 3 register: boiler enable, address 2300.
                    try:
                        result = client.read_holding_registers(2300 + user_input[CONF_REGISTER_OFFSET], count=1, slave=unit)
                    except TypeError:
                        result = client.read_holding_registers(2300 + user_input[CONF_REGISTER_OFFSET], count=1, unit=unit)
                    return not result.isError()
                finally:
                    client.close()
            if await self.hass.async_add_executor_job(test):
                await self.async_set_unique_id(f"{host}:{port}:{unit}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"KWB Multifire ({host})", data=user_input)
            errors["base"] = "cannot_connect"
        schema = vol.Schema({
            vol.Required(CONF_HOST, default="192.168.33.44"): str,
            vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(int, vol.Range(min=1,max=65535)),
            vol.Required(CONF_UNIT_ID, default=DEFAULT_UNIT): vol.All(int, vol.Range(min=0,max=247)),
            vol.Required(CONF_REGISTER_OFFSET, default=0): vol.In([0, -1]),
            vol.Required(CONF_SCAN_INTERVAL, default=15): vol.All(int, vol.Range(min=5,max=300)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
