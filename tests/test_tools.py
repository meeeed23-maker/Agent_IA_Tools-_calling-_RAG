from pathlib import Path
import sys
import pytest
SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from tools import calculer, CALCULATRICE, convertir_unite
'''
print(convertir_unite(
    valeur=42,
    de="km",
    vers="dollar"
))
# Test 1 : addition
print("Test 1:", calculer("10 + 5"))

# Test 2 : multiplication
print("Test 2:", calculer("10 * 5"))

# Test 3 : puissance
print("Test 3:", calculer("2 ** 3"))

# Test 4 : parenthèses
print("Test 4:", calculer("(10 + 5) * 2"))

# Test 5 : expression de l'exercice
print("Test 5:", calculer("(17.5 * 42) + 3**4"))

# Test 6 : division par zéro
try:
    print("Test 6:", calculer("10 / 0"))
except ZeroDivisionError as e:
    print("Test 6 (erreur attendue - ZeroDivisionError):", e)

# Test 7 : expression interdite
try:
    print("Test 7:", calculer("__import__('os')"))
except ValueError as e:
    print("Test 7 (erreur attendue - ValueError):", e)

print("\nVérification de l'outil Gemini :")
print(CALCULATRICE) '''
def test_calculatrice_addition():
    assert calculer("10 + 5") == 15

def test_calculatrice_multiplication():
    assert calculer("10 * 5") == 50

def test_division_par_zero():
    # On vérifie que l'erreur est bien levée
    with pytest.raises(ZeroDivisionError):
        calculer("10 / 0")

def test_conversion_impossible():
    resultat = convertir_unite(valeur=10, de="km", vers="dollar")
    assert "erreur" in resultat
