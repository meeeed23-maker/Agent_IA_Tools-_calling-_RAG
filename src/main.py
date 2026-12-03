#from llm import repondre


# ==================================================
# TEST 1 : CALCULATRICE
# ==================================================

#def test_calculatrice():

    #question = "Combien font 125 * 8 + 50 ?"

    #print("\n===== TEST 1 : CALCULATRICE =====")

    #resultat = repondre(question)

    #print(resultat)

# ==================================================
# TEST 2 : DATE DU JOUR
# ==================================================

#def test_date():

   # question = "Quelle est la date du jour ?"

    #print("\n===== TEST 2 : DATE DU JOUR =====")

   # resultat = repondre(question)

   # print(resultat)

# ==================================================
# TEST 3 : CONVERSION D'UNITES
# ==================================================

#def test_convertir():

    #question = "Convertis 100 kilometres en miles."

   # print("\n===== TEST 3 : CONVERSION D'UNITES =====")

   # resultat = repondre(question)

   # print(resultat)

# ==================================================
# TEST 4 : METEO_CLIENT
# ==================================================

#def test_meteo():

   #question = "Quel temps fait-il à Casablanca ?"

    #print("\n===== TEST 4 : METEO =====")

 #   resultat = repondre(question)

 #   print(resultat)



# ==================================================
# TEST 5 : CHANGE
# ==================================================

#def test_taux_change():
    #question = "Convertis 100 EUR en USD."
 #   print("\n===== TEST 5 : TAUX DE CHANGE =====")

 #   resultat = repondre(question)

 #   print(resultat)

# ==================================================
# PROGRAMME PRINCIPAL
# ==================================================

#if __name__ == "__main__":

    #test_calculatrice()
    #test_date()
   # test_convertir()
  #  test_meteo()
 #   test_taux_change()

#    print("\n===== FIN DES TESTS =====")



#--------------------------------------------------------------------------------------------

from agent import agent


# ==================================================
# 1. INTERFACE UTILISATEUR
# ==================================================

def lancer_application():

    print("=" * 50)
    print("       ASSISTANT IA - GEMINI + RAG + TOOLS")
    print("=" * 50)

    print("\nBienvenue ! Posez vos questions.")
    print("Tapez 'exit' pour quitter.")

    # Boucle de dialogue avec l'utilisateur

    while True:

        try:

            question = input("\nUtilisateur : ").strip()

            # Vérification de la saisie

            if not question:
                continue

            # Arrêt de l'application

            if question.lower() in ["exit", "quit", "stop"]:
                print("\nAu revoir !")
                break

            # Transmission de la question à l'agent

            print("\nAgent en cours de traitement...")

            reponse = agent.repondre(question)

            # Affichage de la réponse

            print("\nAssistant :", reponse)

        except KeyboardInterrupt:

            print("\n\nApplication interrompue.")
            break

        except Exception as e:

            print(f"\nUne erreur est survenue : {e}")


# ==================================================
# 2. POINT D'ENTREE DE L'APPLICATION
# ==================================================

if __name__ == "__main__":

    lancer_application()



