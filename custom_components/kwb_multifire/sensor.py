import json
from pathlib import Path
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import UnitOfTemperature, PERCENTAGE
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN
from .coordinator import SENSORS

STATUS={0:"Aus",1:"Bereitschaft",2:"Zünden Warten",3:"Zünden",4:"Betrieb",5:"Abstellen",6:"Störung"}
class KWBSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, desc):
        super().__init__(coordinator); self.desc=desc
        self._attr_name=desc["name"]; self._attr_unique_id=f"{DOMAIN}_{desc['key']}"
        self._attr_native_unit_of_measurement=desc.get("unit") or None
        if desc.get("device_class")=="temperature": self._attr_device_class="temperature"
        self._attr_has_entity_name=True
        self._attr_extra_state_attributes={"modbus_register":desc["address"]}
    @property
    def native_value(self):
        raw=self.coordinator.data.get(self.desc["address"])
        if raw is None: return None
        if self.desc["kind"]=="state": return STATUS.get(raw,f"Unbekannter Status ({raw})")
        if self.desc["kind"]=="binary": return "Ein" if raw else "Aus"
        if self.desc["kind"]=="long": raw=self.coordinator.data.get(2336,raw)
        return raw*self.desc.get("scale",1)

class KWBAlarmSensor(CoordinatorEntity, SensorEntity):
    def __init__(self,coordinator):
        super().__init__(coordinator); self._attr_name="Aktive Störungen"; self._attr_unique_id=f"{DOMAIN}_active_alarms"; self._attr_icon="mdi:alert-circle"; self._attr_entity_category=None
    @property
    def native_value(self): return len(self.coordinator.active_alarms)
    @property
    def extra_state_attributes(self): return {"alarms":self.coordinator.active_alarms,"alarm_codes":[a['code'] for a in self.coordinator.active_alarms]}

async def async_setup_entry(hass,entry,async_add_entities):
    c=hass.data[DOMAIN][entry.entry_id]
    async_add_entities([KWBSensor(c,d) for d in SENSORS]+[KWBAlarmSensor(c)])
