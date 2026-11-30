# RAPT Cloud (BierSensor)

Home-Assistant-Integration für die **KegLand RAPT Pill** über das (alte) RAPT-Portal app.rapt.io.
Login mit E-Mail + API-Secret, Abfrage alle 5 Minuten, nur ausgehende Verbindungen
(Home Assistant muss von aussen nicht erreichbar sein).

## Sensoren (erste Pill)
`sensor.rapt_pill_sg`, `sensor.rapt_pill_plato`, `sensor.rapt_pill_temperatur`, `sensor.rapt_pill_akku`,
`sensor.rapt_pill_wlan`, `sensor.rapt_pill_letzte_messung`, `sensor.rapt_pill_firmware`.
Weitere Pills bekommen ihren Namen als Zusatz.

## Installation über HACS
1. HACS → ⋮ → **Benutzerdefinierte Repositories**
2. URL `https://github.com/Roman6325-735/rapt-biersensor`, Typ **Integration** → Hinzufügen
3. „RAPT Cloud (BierSensor)“ öffnen → **Herunterladen** → Home Assistant neu starten
4. Einstellungen → Geräte & Dienste → Integration hinzufügen → „RAPT Cloud (BierSensor)“
   → E-Mail des RAPT-Kontos + API-Secret (app.rapt.io → Account → API Secrets)

## Grenzen
- Funktioniert nur, solange die Pill ans alte Portal meldet (Firmware 1.x). Pills mit Firmware 2.0 melden nur noch an brew.rapt.io.
- RAPT schaltet das alte Portal am 31.12.2026 ab.

Schnittstelle: `https://id.rapt.io/connect/token` (Passwort-Login mit API-Secret) und
`https://api.rapt.io/api/Hydrometers/GetHydrometers`.

Lizenz: MIT (siehe LICENSE).
