from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature, PERCENTAGE
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .coordinator import NUMBERS
class KWBNumber(CoordinatorEntity, NumberEntity):
    def __init__(self,c,d):
        super().__init__(c); self.d=d; self._attr_name=d['name']; self._attr_unique_id=f"{DOMAIN}_{d['key']}"; self._attr_native_min_value=d['min']; self._attr_native_max_value=d['max']; self._attr_native_step=1; self._attr_mode=NumberMode.BOX; self._attr_native_unit_of_measurement=d.get('unit') or None; self._attr_icon="mdi:tune"; self._attr_extra_state_attributes={"modbus_register":d['address']}
    @property
    def native_value(self): return self.coordinator.data.get(self.d['address'])
    async def async_set_native_value(self,value): await self.coordinator.async_write(self.d['address'],round(value))
async def async_setup_entry(hass,entry,async_add_entities):
    c=hass.data[DOMAIN][entry.entry_id]; async_add_entities([KWBNumber(c,d) for d in NUMBERS])
