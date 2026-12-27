from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
class KWBBoilerSwitch(CoordinatorEntity,SwitchEntity):
    def __init__(self,c):
        super().__init__(c); self._attr_name="Kessel Anlage Ein/Aus"; self._attr_unique_id=f"{DOMAIN}_boiler_enable"; self._attr_icon="mdi:fire"
    @property
    def is_on(self): return bool(self.coordinator.data.get(2300,0))
    async def async_turn_on(self,**kwargs): await self.coordinator.async_write(2300,1)
    async def async_turn_off(self,**kwargs): await self.coordinator.async_write(2300,0)
async def async_setup_entry(hass,entry,async_add_entities): async_add_entities([KWBBoilerSwitch(hass.data[DOMAIN][entry.entry_id])])
