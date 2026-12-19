### pour trier les combats par date dans profil
from datetime import datetime

### pour le hachage
from passlib.context import CryptContext
password_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
print("password_ctx défini:", password_ctx)

### Importer db.py
import sys
import os
# Ajouter le chemin du répertoire parent au sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import db



def tri_par_date(dictionnaire):
    """
    Trie un dictionnaire en fonction des clés, qui sont des dates sous forme de chaîne de caractères.
    """
    
    try:
        # La fonction `datetime.strptime` convertit chaque clé en objet datetime pour permettre un tri chronologique.
        dictionnaire_trie = dict(sorted(
            dictionnaire.items(),
            key=lambda x: datetime.strptime(x[0], "%Y-%m-%d %H:%M:%S"),
            reverse=True
        ))
    except ValueError as e:
        #print("Erreur de format de date :", e)
        return {}
    
    return dictionnaire_trie



def hach_mdp () :
    try : 
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute ("SELECT mail, mdp FROM utilisateur")
                utilisateurs = cur.fetchall()
            
            for utilisateur in utilisateurs:
                    mail = utilisateur[0]
                    mdp_clair = utilisateur[1]

                    # Vérification si le mot de passe est déjà haché
                    if mdp_clair and mdp_clair.startswith("$2b$"):
                        print(f"Le mot de passe pour {mail} est déjà haché, il sera ignoré.")
                        continue
                    
                    # Vérifie si le mot de passe est vide ou None
                    if not mdp_clair:  
                        print(f"Le mot de passe pour {mail} est vide, il sera ignoré.")
                        continue

                    mdp_hache = password_ctx.hash(mdp_clair)

                    with conn.cursor() as cur:
                        cur.execute("UPDATE utilisateur SET mdp = %s WHERE mail = %s", (mdp_hache, mail))
                        print(f"Mot de passe haché pour {mail}")

    except Exception as e:
        print("Erreur lors de la hachage des mots de passe :", e)
