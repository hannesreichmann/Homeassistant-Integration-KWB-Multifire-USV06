from homeassistant.components.select import SelectEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .coordinator import SELECTS
class KWBSelect(CoordinatorEntity,SelectEntity):
    def __init__(self,c,d):
        super().__init__(c); self.d=d; self._attr_name=d['name']; self._attr_unique_id=f"{DOMAIN}_{d['key']}"; self._attr_options=list(d['options'].values()); self._attr_icon="mdi:format-list-bulleted"
    @property
    def current_option(self): return self.d['options'].get(str(self.coordinator.data.get(self.d['address'])))
    async def async_select_option(self,option):
        code=next(int(k) for k,v in self.d['options'].items() if v==option); await self.coordinator.async_write(self.d['address'],code)
async def async_setup_entry(hass,entry,async_add_entities):
    c=hass.data[DOMAIN][entry.entry_id]; async_add_entities([KWBSelect(c,d) for d in SELECTS])
