import json
import asyncio
from datetime import timedelta
from pathlib import Path
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.exceptions import HomeAssistantError
from pymodbus.client import ModbusTcpClient
from .const import DOMAIN, CONF_UNIT_ID, CONF_REGISTER_OFFSET, CONF_SCAN_INTERVAL

BASE = Path(__file__).parent
SENSORS = json.loads((BASE / "sensors.json").read_text(encoding="utf-8"))
ALARMS = {int(k): v for k, v in json.loads((BASE / "alarms.json").read_text(encoding="utf-8")).items()}
# Writable registers deliberately limited to documented control/settings fields.
NUMBERS = [
 {"key":"buffer_max","name":"Puffer 0 Temperatur Maximum","address":2307,"min":0,"max":90,"unit":"°C"},
 {"key":"buffer_min","name":"Puffer 0 Temperatur Minimum","address":2308,"min":0,"max":90,"unit":"°C"},
 {"key":"boiler_target_2","name":"Kesseltemperatur Soll 2","address":2314,"min":65,"max":90,"unit":"°C"},
 {"key":"fuel_factor","name":"Brennstofffaktor","address":2391,"min":10,"max":700,"unit":"%"},
 {"key":"ignition_time","name":"Zündzeit","address":2495,"min":10,"max":15,"unit":"min"},
 {"key":"ignition_wait","name":"Wartezeit Zündung","address":2496,"min":30,"max":300,"unit":"s"},
 {"key":"secondary_air_factor","name":"SL Korrekturfaktor","address":2497,"min":80,"max":120,"unit":"%"},
 {"key":"primary_air_factor","name":"PL Korrekturfaktor","address":2498,"min":80,"max":140,"unit":"%"},
 {"key":"ember_bed_ignition","name":"Glutbett Zündung","address":2499,"min":250,"max":450,"unit":""},
]
SELECTS = [{"key":"buffer_program","name":"Puffer 0 Programm","address":2309,"options":{"0":"Zeitprogramm","1":"Temperatur","2":"Aus","3":"Handbetrieb"}}]

class KWBDataUpdateCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        self.entry = entry
        self.host = entry.data["host"]
        self.port = entry.data["port"]
        self.unit = entry.data[CONF_UNIT_ID]
        self.offset = entry.data[CONF_REGISTER_OFFSET]
        self.client = ModbusTcpClient(self.host, port=self.port, timeout=4)
        self._addresses = sorted({s["address"] for s in SENSORS if s["kind"] != "long"} | {s["address"] for s in SENSORS if s["kind"] == "long"} | {n["address"] for n in NUMBERS} | {2300,2309} | set(range(2315,2331)))
        super().__init__(hass, logger=__import__('logging').getLogger(__name__), name=DOMAIN, update_interval=timedelta(seconds=entry.data[CONF_SCAN_INTERVAL]))

    def _read(self):
        if not self.client.connect(): raise UpdateFailed("Verbindung zur KWB fehlgeschlagen")
        values = {}
        # Read consecutive known register runs to reduce TCP round trips.
        addrs = sorted(self._addresses)
        runs=[]
        for a in addrs:
            if not runs or a > runs[-1][-1] + 1 or len(runs[-1]) >= 100: runs.append([a])
            else: runs[-1].append(a)
        for run in runs:
            try:
                try: rr = self.client.read_holding_registers(run[0]+self.offset, count=len(run), slave=self.unit)
                except TypeError: rr = self.client.read_holding_registers(run[0]+self.offset, count=len(run), unit=self.unit)
                if rr.isError(): raise IOError(str(rr))
                values.update({a: v for a,v in zip(run,rr.registers)})
            except Exception:
                # Some firmware rejects ranges containing reserved registers; retry individually.
                for a in run:
                    try:
                        try: rr = self.client.read_holding_registers(a+self.offset,count=1,slave=self.unit)
                        except TypeError: rr = self.client.read_holding_registers(a+self.offset,count=1,unit=self.unit)
                        if not rr.isError(): values[a]=rr.registers[0]
                    except Exception: pass
        # 32-bit Betriebsstunden (two words, big-endian word order).
        a=2336+self.offset
        try:
            try: rr=self.client.read_holding_registers(a,count=2,slave=self.unit)
            except TypeError: rr=self.client.read_holding_registers(a,count=2,unit=self.unit)
            if not rr.isError() and len(rr.registers)>=2: values[2336]=(rr.registers[0]<<16)|rr.registers[1]
        except Exception: pass
        if 2300 not in values: raise UpdateFailed("Keine gültige Antwort auf Modbus-Register 2300")
        return values

    async def _async_update_data(self):
        try: return await self.hass.async_add_executor_job(self._read)
        except Exception as err: raise UpdateFailed(f"KWB Modbus-Fehler: {err}") from err

    def _write(self, address, value):
        if not self.client.connect(): raise HomeAssistantError("Keine Verbindung zur KWB")
        try:
            try: result=self.client.write_register(address+self.offset, int(value), slave=self.unit)
            except TypeError: result=self.client.write_register(address+self.offset, int(value), unit=self.unit)
            if result.isError(): raise HomeAssistantError(f"Schreibfehler Register {address}: {result}")
        finally: self.client.close()

    async def async_write(self, address, value):
        await self.hass.async_add_executor_job(self._write,address,value)
        await self.async_request_refresh()

    async def async_clear_alarms(self):
        await self.async_write(2302,1)
        # Clear command is a pulse; hold it briefly, then return to zero.
        await asyncio.sleep(0.5)
        await self.hass.async_add_executor_job(self._write,2302,0)
        await self.async_request_refresh()

    @property
    def active_alarms(self):
        active=[]
        for base in range(0,256,16):
            word=self.data.get(2315+base//16,0)
            for bit in range(16):
                code=base+bit
                if word & (1<<bit): active.append({"code":code,"message":ALARMS.get(code,f"Unbekannter KWB-Alarm {code}")})
        return active

    async def async_shutdown(self):
        await self.hass.async_add_executor_job(self.client.close)
