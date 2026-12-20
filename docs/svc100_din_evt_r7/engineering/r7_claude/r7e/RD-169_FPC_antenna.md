# RD-169 — Internal FPC antenna (engineering candidate)

**Status:** CAD mounting and a test plan only. No RF measurement was done, and no compliance is claimed.

## 1. Candidate

| Item | Value | Source |
|---|---|---|
| Part | Molex **146153-0100**, 34.9 × 9.0 × 0.1 mm flexible antenna, 100 mm Ø1.13 mm micro-coax, U.FL-compatible plug | Molex product spec PS-146153-100-001 / Molex flyer 987650-5892 |
| Type | balanced, dipole-type, linear polarisation | Molex application spec AS-146153-100-001 |
| 2.4–2.5 GHz | peak gain **3.0 dBi**, total efficiency > 75 %, S11 < −10 dB (100 mm cable, on the recommended PC/ABS housing) | Molex product spec |
| Mounting | double-sided adhesive (peel and stick) | Molex flyer |
| Price | about US$1.3 (distributor list price, indicative) | Octopart |

## 2. CAD (gen_case_evt_r7e.py, variant FPC)

- The antenna is bonded under the nose front face (inside surface of the cover) between two moulded locating ribs, inherited from R7D.
- **New in R7E:** two snap-in cable clips moulded to the inner nose wall, on the cable route. They are named cable clip 1 and 2 (cover) and are printed with the cover.
  - Clip bore is Ø1.8 mm for the Ø1.13 mm cable, which gives 0.33 mm radial play on the real cable.
  - The entry slot is 0.9 mm (snap-in).
  - The CAD models the cable as Ø1.6 mm. Its tolerance check therefore reports nominal 0.10 / worst −0.20 mm, which is the clip gripping the over-sized model cable. This contact is intended and is not an interference with another part.
- Cable route: from the U2 U.FL socket, up the HMI side of the enclosure, through both clips, to the feed point.
  - Closed length 75.1 mm.
  - With the cover lifted 30 mm for mating, 95.4 mm is needed. The 100 mm cable therefore leaves 4.6 mm, which is tight. **Consider the 146153-0150 (150 mm)** or mate the cable before the cover is placed; confirm on the first EVT assembly.
- Insulation: no metal is outside the enclosure. The FPC is ≥ 28.6 mm from any MAINS housing. The cable is 5.30 mm (worst case) from the K4 case and 15.55 mm from the K4 contact half; see RD-167, item U.FL / antenna cable.

## 3. ESP32 module certification (U2 = ESP32-WROOM-32UE-N4)

Carried over from R7D RD-162. These are official records; nothing new was retrieved in R7E.

| Item | Status |
|---|---|
| FCC ID 2AC7Z-ESPWROOM32UE | original grant 2020 (dipole 2.33 dBi), C2PC 2022 (PIFA 4 dBi) |
| Molex 146153 against the grant | dipole type at **3.0 dBi > 2.33 dBi** → outside the dipole condition. FCC/IC reuse would need a C2PC or a new test |
| Thailand (NBTC SDoC, TS 1035-2562) | the product is tested as a whole (RF report). The 2.4 GHz WLAN limit is **100 mW e.i.r.p. (20 dBm)** |
| N4 ordering code | 4 MB standard part (from the C2PC manual table; the code is not printed in the grant) |

**New finding (firmware configuration):**
- The firmware sets no TX-power limit. No `CONFIG_ESP_PHY_MAX_WIFI_TX_POWER` or `esp_wifi_set_max_tx_power()` was found in the repository.
- The ESP32 maximum 802.11b output is about 19.5 dBm (Espressif data, to be confirmed against the v2.1 RF table).
- With the 3.0 dBi antenna minus about 0.3 dB of cable loss, e.i.r.p. could reach **≈ 22 dBm, above the 20 dBm NBTC limit**.
- Requirement: cap the TX power in firmware to keep e.i.r.p. ≤ 20 dBm with margin (e.g. conducted ≤ 16 dBm), and verify by measurement. Not changed here, because firmware is outside this hardware branch.

## 4. RF test plan (to run on EVT hardware; nothing done yet)

**Samples**
- A: Molex 146153-0100 as mounted in the CAD.
- B (**control**): Espressif reference antenna, the IPEX dipole 2.33 dBi from the 2020 grant, routed the same way.
- C: Molex 146153-0150 (longer cable) if the assembly length check fails.

**Configurations**

| # | Mounting | Purpose |
|---|---|---|
| 1 | open bench, board only, antenna free | baseline |
| 2 | closed plastic enclosure on a DIN rail, free space | enclosure detuning |
| 3 | in a **plastic** consumer unit, cover closed, nose through the cover | normal installation |
| 4 | in a **metal** consumer unit, metal cover/door closed, nose through the cover cut-out | worst case |
| 5 | as 4, with 2 neighbouring DIN devices (MCB) left and right | metal neighbours |

**Measurements per configuration, A and B**
1. S11 at the U.FL through a short calibrated pigtail (VNA). Pass criterion: < −10 dB across 2.400–2.4835 GHz.
2. Conducted TX power at the U.FL (RF test firmware, channels 1/7/13, 802.11b/g/n).
3. TRP and peak e.i.r.p. in an anechoic chamber (lab); check e.i.r.p. ≤ 20 dBm at the firmware power cap.
4. Field check: RSSI and iperf throughput at 1 m, 5 m and 10 m through one wall, 8 orientations; packet loss and reconnect count over 24 h.
5. Coexistence: Wi-Fi with all 4 relays switching (EMI), and with LAN active (LAN variant).

**Reporting:** A against B as a delta for each configuration. Accept A if its TRP is within 2 dB of B in configurations 2–4 and S11 is met. Otherwise keep the SMA fallback (R7D RD-162).

The NBTC SDoC RF report (RD-164 lab list) is a separate, formal test. The plan above is engineering only.
