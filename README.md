[README.md](https://github.com/user-attachments/files/36891897/README.md)
# KWB Multifire Comfort 3 – Home Assistant

Custom integration for KWB USV06 Comfort 3 via Modbus TCP, based on the supplied `intercom_parameter_usv06_3_115.xls` and `co_c3_usv06_3123_alarmliste.xls`.

## Installation via HACS
1. Push this repository to your own GitHub repository (or add its URL in HACS as a custom **Integration** repository).
2. In HACS → Integrations → ⋮ → Custom repositories, add the repository URL and select **Integration**.
3. Install **KWB Multifire Comfort 3**, restart Home Assistant.
4. Settings → Devices & services → Add integration → KWB Multifire Comfort 3.
5. Host `192.168.33.44`, port `502`, unit ID usually `1`; register offset defaults to `0`.

## Entities
Provides boiler/flue/return/flame temperatures, O₂, combustion/fan/pump states, buffer and heating circuit temperatures HK0/HK1/HK2, operating hours, boiler status and active alarm details. Writable entities include boiler enable, boiler target temperatures, buffer limits/program, fuel factor and ignition/air correction parameters. An alarm acknowledge button writes register 2302 as a short pulse.

## Important commissioning notes
- This integration writes to the controller. Incorrect settings can affect combustion and heating operation. Use writable number entities only with KWB-approved setpoints and limits; changing fuel, ignition and air correction parameters can impair safe operation. Keep the physical boiler safety systems active.
- The register addresses are used as supplied in the KWB Intercom parameter list. If the first-connection test fails or values are consistently shifted, try register offset `-1` only after confirming the addressing convention with KWB documentation.
- Modbus unit ID defaults to 1; change it if your Intercom gateway uses another ID.
- 32-bit Betriebsstunden are decoded as two big-endian words. Verify against the KWB display on first commissioning.
- Status mapping (0–6) and alarm descriptions are taken from the supplied KWB sheets. Alarm bit ordering assumes bit 0 is the lowest alarm number in each 16-bit word.

## Repository layout
`custom_components/kwb_multifire/` is the integration directory.
