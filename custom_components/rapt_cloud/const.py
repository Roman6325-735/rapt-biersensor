"""Konstanten fuer die RAPT-Cloud-Integration (altes Portal app.rapt.io)."""

DOMAIN = "rapt_cloud"

# Die Pill sendet hoechstens alle 15 min. Alle 5 min abfragen (RAPT erlaubt ~5 Anfragen pro Minute).
SCAN_INTERVAL = 300

URL_TOKEN = "https://id.rapt.io/connect/token"
URL_HYDROMETERS = "https://api.rapt.io/api/Hydrometers/GetHydrometers"
# Oeffentliche Client-ID fuer Benutzer-Logins mit API-Secret (wie in anderen RAPT-Integrationen)
CLIENT_ID = "rapt-user"

CONF_EMAIL = "email"
CONF_SECRET = "api_secret"
