from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
class KWBAlarmClearButton(CoordinatorEntity,ButtonEntity):
    def __init__(self,c):
        super().__init__(c); self._attr_name="KWB Alarme quittieren"; self._attr_unique_id=f"{DOMAIN}_clear_alarms"; self._attr_icon="mdi:alarm-light-off"
    async def async_press(self): await self.coordinator.async_clear_alarms()
async def async_setup_entry(hass,entry,async_add_entities): async_add_entities([KWBAlarmClearButton(hass.data[DOMAIN][entry.entry_id])])
