import ast
import operator
from datetime import date


from google.genai import types
from pydantic import BaseModel, Field, ValidationError

from api_clients import OpenMeteoClient, FrankfurterClient


# ==================================================
# OUTIL 1 : CALCULATRICE SECURISEE
# ==================================================

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow
}
class ParametresCalcul(BaseModel):
    operation: str
    a: float
    b: float

def calculer(expression: str):

    expression = expression.replace(",", ".")
    arbre = ast.parse(expression, mode="eval")

    def evaluer(noeud):

        if isinstance(noeud, ast.Constant):
            if type(noeud.value) not in (int, float):
                raise ValueError("Nombre invalide")
            return noeud.value

        elif isinstance(noeud, ast.UnaryOp):
            if isinstance(noeud.op, ast.USub):
                return -evaluer(noeud.operand)
            elif isinstance(noeud.op, ast.UAdd):
                return evaluer(noeud.operand)
            raise ValueError("Operation interdite")

        elif isinstance(noeud, ast.BinOp):

            operateur = type(noeud.op)

            if operateur not in OPERATIONS:
                raise ValueError("Operation interdite")

            gauche = evaluer(noeud.left)
            droite = evaluer(noeud.right)

            resultat = OPERATIONS[operateur](gauche, droite)

            if abs(resultat) > 1e100:
                raise ValueError("Resultat trop important")

            return resultat

        else:
            raise ValueError("Expression interdite")

    return evaluer(arbre.body)


# Declaration Gemini : calculatrice

CALCULATRICE = types.FunctionDeclaration(
    name="calculer",
    description="Evalue une expression arithmetique.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Expression mathematique a calculer."
            }
        },
        "required": ["expression"]
    }
)

# ==================================================
# OUTIL 2 : DATE DU JOUR
# ==================================================

def date_du_jour():
    """Retourne la date actuelle."""
    return date.today().isoformat()


DATE_DU_JOUR = types.FunctionDeclaration(
    name="date_du_jour",
    description="Retourne la date actuelle. Ne necessite aucun argument.",
    parameters_json_schema={
        "type": "object",
        "properties": {}
    }
)

# ==================================================
# OUTIL 3 : CONVERSION DES UNITES
# ==================================================

# 1. Modele Pydantic : validation des arguments

class ArgsConvertir(BaseModel):

    valeur: float
    de: str = Field(min_length=1)
    vers: str = Field(min_length=1)


# 2. Fonction Python : execution de la conversion

def convertir_unite(**kwargs):
    """Convertit une valeur entre km/miles, C/F et kg/lb."""

    try:
        a = ArgsConvertir(**kwargs)

    except ValidationError as e:
        return {"erreur": f"Arguments invalides : {e.errors()}"}

    valeur = a.valeur
    de = a.de.strip().lower()
    vers = a.vers.strip().lower()

    # Normalisation des unites

    unites = {
        "km": "km",
        "kilometre": "km",
        "kilometres": "km",
        "miles": "miles",
        "mile": "miles",
        "mi": "miles",

        "c": "c",
        "°c": "c",
        "celsius": "c",

        "f": "f",
        "°f": "f",
        "fahrenheit": "f",

        "kg": "kg",
        "kilogramme": "kg",
        "kilogrammes": "kg",

        "lb": "lb",
        "lbs": "lb",
        "livre": "lb",
        "livres": "lb"
    }

    if de not in unites or vers not in unites:
        return {"erreur": "Unite non prise en charge."}

    de = unites[de]
    vers = unites[vers]

    # Conversion

    if de == vers:
        resultat = valeur

    elif de == "km" and vers == "miles":
        resultat = valeur * 0.621371

    elif de == "miles" and vers == "km":
        resultat = valeur / 0.621371

    elif de == "c" and vers == "f":
        resultat = (valeur * 9 / 5) + 32

    elif de == "f" and vers == "c":
        resultat = (valeur - 32) * 5 / 9

    elif de == "kg" and vers == "lb":
        resultat = valeur * 2.20462

    elif de == "lb" and vers == "kg":
        resultat = valeur / 2.20462

    else:
        return {
            "erreur": f"Conversion impossible de {de} vers {vers}."
        }

    return round(resultat, 4)


# 3. Declaration Gemini : conversion des unites

CONVERTIR_UNITE = types.FunctionDeclaration(
    name="convertir_unite",
    description=(
        "Convertit une valeur entre kilometres et miles, "
        "Celsius et Fahrenheit, kilogrammes et livres."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "valeur": {
                "type": "number",
                "description": "Valeur numerique a convertir."
            },
            "de": {
                "type": "string",
                "description": "Unite de depart : km, miles, C, F, kg ou lb."
            },
            "vers": {
                "type": "string",
                "description": "Unite cible : km, miles, C, F, kg ou lb."
            }
        },
        "required": ["valeur", "de", "vers"]
    }
)

# ==================================================
# OUTIL 4 : METEO (Open-Meteo API)
# ==================================================

# Creation du client Open-Meteo

meteo_client = OpenMeteoClient()


def get_weather(ville: str):
    """Retourne la meteo actuelle d'une ville."""

    try:
        return meteo_client.meteo_actuelle(ville)

    except Exception as e:
        return {"erreur": str(e)}


# Declaration Gemini : meteo

GET_WEATHER = types.FunctionDeclaration(
    name="get_weather",
    description=(
        "Obtient la meteo actuelle d'une ville. "
        "Retourne la temperature, la vitesse du vent "
        "et le code meteorologique."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "ville": {
                "type": "string",
                "description": "Nom de la ville, par exemple Tanger ou Rabat."
            }
        },
        "required": ["ville"]
    }
)


# ==================================================
# OUTIL 5 : TAUX DE CHANGE (Frankfurter API)
# ==================================================

# Creation du client Frankfurter

change_client = FrankfurterClient()


def taux_de_change(
    montant: float,
    devise_source: str,
    devise_cible: str
) -> dict:
    """
    Convertit un montant d'une devise vers une autre
    en utilisant l'API Frankfurter.
    """

    try:
        return change_client.taux_de_change(
            montant,
            devise_source,
            devise_cible
        )

    except Exception as e:
        return {"erreur": str(e)}


# Declaration Gemini : taux de change

TAUX_DE_CHANGE = types.FunctionDeclaration(
    name="taux_de_change",
    description=(
        "Convertit un montant d'une devise vers une autre "
        "en utilisant les taux de change de reference de la BCE. "
        "Exemples : EUR vers USD, USD vers MAD, EUR vers GBP."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "montant": {
                "type": "number",
                "description": "Montant a convertir."
            },
            "devise_source": {
                "type": "string",
                "description": "Code ISO de la devise source, par exemple EUR."
            },
            "devise_cible": {
                "type": "string",
                "description": "Code ISO de la devise cible, par exemple USD."
            }
        },
        "required": [
            "montant",
            "devise_source",
            "devise_cible"
        ]
    }
)

# ==================================================
# 6. REGISTRE DES OUTILS
# ==================================================

REGISTRE_OUTILS = {
    "calculer": calculer,
    "date_du_jour": date_du_jour,
    "convertir_unite": convertir_unite,
    "get_weather": get_weather,
    "taux_de_change": taux_de_change
}
def executer_outil(nom: str, args: dict | None = None):
    """Exécute un outil enregistré et retourne son résultat ou une erreur."""
    if nom not in REGISTRE_OUTILS:
        return {"erreur": f"Outil inconnu : {nom}"}

    try:
        return REGISTRE_OUTILS[nom](**(args or {}))
    except Exception as e:
        return {"erreur": str(e)
        }