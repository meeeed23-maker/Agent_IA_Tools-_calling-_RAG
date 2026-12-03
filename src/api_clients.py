
import requests
import logging

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

log = logging.getLogger("api")


# ==================================================
# 1. GESTION DES ERREURS TRANSITOIRES
# ==================================================

class ErreurTransitoire(Exception):
    pass


# ==================================================
# 2. CLIENT API DE BASE
# ==================================================

class BaseAPIClient:

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(
            multiplier=1,
            min=1,
            max=8
        ),
        retry=retry_if_exception_type(ErreurTransitoire),
        reraise=True
    )
    def _get(self, url: str, params: dict = None) -> dict:

        try:
            r = requests.get(
                url,
                params=params,
                timeout=(3, 10)
            )

        except (
            requests.Timeout,
            requests.ConnectionError
        ) as e:
            log.warning("Erreur réseau : %s", e)
            raise ErreurTransitoire(str(e)) from e

        if r.status_code in (429, 500, 502, 503, 504):
            log.warning("Erreur HTTP temporaire : %s", r.status_code)
            raise ErreurTransitoire(
                f"HTTP {r.status_code}"
            )

        r.raise_for_status()

        return r.json()


# ==================================================
# 3. CLIENT OPEN-METEO
# ==================================================

class OpenMeteoClient(BaseAPIClient):

    def __init__(self):

        self.geocoding_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
        )

        self.forecast_url = (
            "https://api.open-meteo.com/v1/forecast"
        )

    def meteo_actuelle(self, ville: str) -> dict:

        # Géolocalisation

        geo = self._get(
            self.geocoding_url,
            {
                "name": ville,
                "count": 10,
                "language": "fr",
                "countryCode": "MA"
            }
        )

        if not geo.get("results"):
            return {
                "erreur": f"Ville introuvable : {ville}"
            }

        lieu = geo["results"][0]

        # Données météo

        data = self._get(
            self.forecast_url,
            {
                "latitude": lieu["latitude"],
                "longitude": lieu["longitude"],
                "current": (
                    "temperature_2m,"
                    "wind_speed_10m,"
                    "weather_code"
                )
            }
        )

        cur = data["current"]

        return {
            "ville": lieu["name"],
            "pays": lieu.get("country"),
            "temperature_c": cur["temperature_2m"],
            "vent_kmh": cur["wind_speed_10m"],
            "weather_code": cur["weather_code"]
        }


# ==================================================
# 4. CLIENT FRANKFURTER
# ==================================================

class FrankfurterClient(BaseAPIClient):

    def __init__(self):

        self.base_url = "https://api.frankfurter.app"

        # Cache local des devises
        self._devises_cache = None

    def obtenir_devises(self) -> dict:
        """Récupère les devises supportées par Frankfurter."""

        if self._devises_cache is None:

            self._devises_cache = self._get(
                f"{self.base_url}/currencies"
            )

        return self._devises_cache

    def taux_de_change(
        self,
        montant: float,
        devise_source: str,
        devise_cible: str
    ) -> dict:
        """
        Convertit un montant entre deux devises
        en utilisant l'API Frankfurter.
        """

        # Normalisation des codes de devises

        devise_source = devise_source.strip().upper()
        devise_cible = devise_cible.strip().upper()

        # Vérification du montant

        if montant <= 0:
            return {
                "erreur": "Le montant doit être positif."
            }

        # Vérification des devises

        devises = self.obtenir_devises()

        if devise_source not in devises:
            return {
                "erreur": (
                    f"Devise source non supportée : {devise_source}. "
                    f"Devises disponibles : {', '.join(devises.keys())}"
                )
            }

        if devise_cible not in devises:
            return {
                "erreur": (
                    f"Devise cible non supportée : {devise_cible}. "
                    f"Devises disponibles : {', '.join(devises.keys())}"
                )
            }

        # Même devise : aucune conversion nécessaire

        if devise_source == devise_cible:
            return {
                "montant_initial": montant,
                "devise_source": devise_source,
                "montant_converti": montant,
                "devise_cible": devise_cible
            }

        # Appel API Frankfurter

        data = self._get(
            f"{self.base_url}/latest",
            {
                "amount": montant,
                "from": devise_source,
                "to": devise_cible
            }
        )

        return {
            "montant_initial": montant,
            "devise_source": devise_source,
            "montant_converti": data["rates"][devise_cible],
            "devise_cible": devise_cible,
            "date_taux": data["date"]
        }

