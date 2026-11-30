"""Sensoren der RAPT Pill.

Die erste Pill bekommt die Entity-IDs, die der Bier-Monitor erwartet:
sensor.rapt_pill_sg, _plato, _temperatur, _akku, _wlan, _letzte_messung, _firmware.
Weitere Pills bekommen ihren Namen als Zusatz.
"""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, SIGNAL_STRENGTH_DECIBELS_MILLIWATT, EntityCategory, UnitOfTemperature
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN


def to_sg(v):
    """RAPT liefert 'Punkte' (1092.5) -> SG 1.0925."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    if v > 500:
        return round(v / 1000.0, 4)
    if 0.9 < v < 1.5:
        return round(v, 4)
    return None


def sg_to_plato(sg):
    return round(-616.868 + 1111.14 * sg - 630.272 * sg**2 + 135.997 * sg**3, 1)


def num(v, nd):
    try:
        return round(float(v), nd)
    except (TypeError, ValueError):
        return None


# key, Name, Einheit, Geraeteklasse, Messart, Icon, Kategorie, Nachkommastellen, Funktion(pill) -> Wert
SENSORS = [
    ("sg", "SG", None, None, SensorStateClass.MEASUREMENT, "mdi:water-opacity", None, 4,
     lambda p: to_sg(p.get("gravity"))),
    ("plato", "Plato", "°P", None, SensorStateClass.MEASUREMENT, "mdi:water-opacity", None, 1,
     lambda p: sg_to_plato(to_sg(p.get("gravity"))) if to_sg(p.get("gravity")) else None),
    ("temperatur", "Temperatur", UnitOfTemperature.CELSIUS, SensorDeviceClass.TEMPERATURE,
     SensorStateClass.MEASUREMENT, None, None, 1, lambda p: num(p.get("temperature"), 2)),
    ("akku", "Akku", PERCENTAGE, SensorDeviceClass.BATTERY, SensorStateClass.MEASUREMENT, None, None, 0,
     lambda p: num(p.get("battery"), 0)),
    ("wlan", "WLAN", SIGNAL_STRENGTH_DECIBELS_MILLIWATT, SensorDeviceClass.SIGNAL_STRENGTH,
     SensorStateClass.MEASUREMENT, None, EntityCategory.DIAGNOSTIC, 0, lambda p: num(p.get("rssi"), 0)),
    ("letzte_messung", "Letzte Messung", None, SensorDeviceClass.TIMESTAMP, None, "mdi:clock-outline", None, None,
     lambda p: dt_util.parse_datetime(p["lastActivityTime"]) if p.get("lastActivityTime") else None),
    ("firmware", "Firmware", None, None, None, "mdi:chip", EntityCategory.DIAGNOSTIC, None,
     lambda p: p.get("firmwareVersion")),
]


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities = []
    for n, (mac, pill) in enumerate(coordinator.data.items()):
        prefix = "RAPT Pill" if n == 0 else f"RAPT Pill {pill.get('name') or n + 1}"
        for desc in SENSORS:
            entities.append(RaptSensor(coordinator, mac, prefix, desc))
    async_add_entities(entities)


class RaptSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = False

    def __init__(self, coordinator, mac, prefix, desc):
        super().__init__(coordinator)
        key, name, unit, dev_class, state_class, icon, category, prec, fn = desc
        self._mac = mac
        self._fn = fn
        self._attr_unique_id = f"rapt_{mac}_{key}"
        self._attr_name = f"{prefix} {name}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dev_class
        self._attr_state_class = state_class
        self._attr_entity_category = category
        if icon:
            self._attr_icon = icon
        if prec is not None:
            self._attr_suggested_display_precision = prec
        pill = coordinator.data.get(mac, {})
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, mac)},
            name=pill.get("name") or "RAPT Pill",
            manufacturer="KegLand",
            model="RAPT Pill",
            sw_version=pill.get("firmwareVersion"),
        )

    @property
    def available(self):
        return super().available and self._mac in (self.coordinator.data or {})

    @property
    def native_value(self):
        pill = (self.coordinator.data or {}).get(self._mac)
        if not pill:
            return None
        try:
            return self._fn(pill)
        except (KeyError, TypeError, ValueError):
            return None
