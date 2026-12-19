from flask import Flask, render_template, request, redirect, url_for, session
import db
import time
from random import randint # pour choisir une carte au hasard à acheter
from utils.utils import tri_par_date, password_ctx, hach_mdp
from itertools import groupby


app = Flask(__name__)

# clé secrète permettant de hacher les mdp
app.secret_key = "49faf7d57985d411d410ed164303e5cc"



@app.route("/")
def home():
    return render_template("accueil.html")



@app.route("/connexion")
def connexion():
    if "username" in session:
        return render_template("/session/connexion_confirmee.html", nickname = session['username'])

    return render_template("session/connexion.html")



@app.route("/authentification", methods=["POST", "get"])
def authentification():
    form_mdp = request.form.get("password")
    form_mail = request.form.get("email")

    # Si l'un des champs est vide, rediriger vers erreur.html
    if not form_mdp or not form_mail:
        return redirect(url_for("error", message = "Veuillez entrer vos informations de connexion."))
    
    try:
        # Connexion à la base de données
        with db.connect() as conn:  
            with conn.cursor() as cur:
                cur.execute("SELECT mail, mdp FROM utilisateur WHERE mail = %s", (form_mail,))
                utilisateur = cur.fetchone()

        # Si l'utilisateur n'existe pas, rediriger vers erreur.html
        if utilisateur is None:
            print(f"Utilisateur avec l'email {form_mail} introuvable.")
            return redirect(url_for("error", message = "Cette utilisateur n'existe pas."))

        # Vérification du mdp
        user_mdp = utilisateur.mdp 
        try:
            if not password_ctx.verify(form_mdp, user_mdp):
                print("Mot de passe incorrect.")
                return redirect(url_for("error", message = "Mot de passe incorrect. Veuillez réessayer."))
        except Exception as e:
            print(f"Erreur lors de la vérification du mot de passe : {e}")
            return redirect(url_for("error", message = "Erreur lors de la vérification du mot de passe."))

        # Authentification réussie, on sauvegarde dans la session
        session["mail"] = form_mail
        with db.connect() as conn:  
            with conn.cursor() as cur:
                cur.execute("SELECT pseudo FROM utilisateur WHERE mail = %s", (form_mail, ))
                session["username"] = cur.fetchone().pseudo
        return redirect(url_for("my_profile"))
    
    except Exception as e:
        print("Erreur lors de l'authentification :", e)
        return redirect(url_for("error", message = "Erreur lors de l'authentification."))



@app.route("/déconnexion")
def logout():
    if "mail" in session :
        session.pop("mail", None)
        session.pop("username")
        return redirect(url_for("connexion"))
    
    return render_template("session/connexion.html")



@app.route("/creer_compte")
def register():
    return render_template("/session/creer_compte.html")



@app.route("/compte_cree", methods=["POST"])
def is_registered():
    pseudo = request.form.get("username")
    mail = request.form.get("email")
    mdp = request.form.get("password")

    if not pseudo or not mail or not mdp:
        return redirect(url_for("register"))

    # On hache le mdp avant de le sauvegarder
    try:
        mdp_hache = password_ctx.hash(mdp)  
    except Exception as e:
        print(f"Erreur lors du hachage du mot de passe : {e}")
        return redirect(url_for("error", message="Erreur interne"))

    try:
        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT pseudo FROM utilisateur WHERE pseudo = %s OR mail = %s", (pseudo, mail))
                if cur.fetchone() is not None:
                    return redirect(url_for("error", message="Pseudo ou mail déjà pris"))

                cur.execute(
                    "INSERT INTO utilisateur(pseudo, mail, mdp, nb_uav) VALUES (%s, %s, %s, %s)",
                    (pseudo, mail, mdp_hache, 0)
                )
        return render_template("/session/compte_cree.html", pseudo=pseudo)

    except Exception as e:
        print(f"Erreur lors de la création du compte : {e}")
        return redirect(url_for("error", message="Erreur interne"))



@app.route("/erreur")
def error():
    message = request.args.get("message", "Une erreur est survenue.")
    return render_template("erreur.html", string_message = message)



@app.route("/message")
def message():
    message = request.args.get("message", "")
    return render_template("message.html", string_message = message)



@app.route("/profil_<string:player>")
def profile(player):
    with db.connect() as conn:
        with conn.cursor() as cur:
            
            # pseudo
            cur.execute("SELECT * FROM utilisateur WHERE pseudo = %s", (player,))
            data_player = cur.fetchone()

            # deck
            cur.execute("""
                        SELECT * 
                        FROM deck 
                        WHERE pseudo = %s
                        EXCEPT
                        SELECT *
                        FROM deck
                        WHERE titre LIKE \'__purchase%%\' 
                        AND titre LIKE \'%%__\'
                        """, (player,))
            deck_list = cur.fetchall()
            generals = {}
            for deck in deck_list:
                cur.execute("SELECT nomc FROM contient WHERE idd = %s", (deck.idd, ))
                g = cur.fetchone()
                generals[deck.titre] = g.nomc

            # partie jouées : récupération des 5 derniers combats
            combats = []
            winner_bool = []
            played_decks = []

            for deck in deck_list:
                
                cur.execute("SELECT * FROM combat NATURAL JOIN timestamp WHERE deckv = %s UNION SELECT * FROM combat NATURAL JOIN timestamp WHERE deckp = %s ORDER BY time DESC LIMIT 5", (deck.idd, deck.idd, ))
                time_combat = cur.fetchall()

                for tc in time_combat:
                    if tc.deckv == deck.idd:
                        winner_bool.append(True)
                        
                    else :
                        winner_bool.append(False)
                    played_decks.append(deck.titre)

                if time_combat :
                    combats.append(time_combat)
            

            timestamps = []

            for enr in combats:
                for elt in enr:
                    timestamps.append(elt.time)

            data_games = {}

            for timestamp in timestamps:
                data_games[str(timestamp)] = [winner_bool[timestamps.index(timestamp)], played_decks[timestamps.index(timestamp)]]
                
            data_games = tri_par_date(data_games)
            five_last_games = list(data_games.items())[:5]

            # renvoyer toutes les informations de profile
            return render_template("profil.html", data_player = data_player, deck_list = deck_list, generals = generals, data_games = five_last_games, nb_partie_jouee = len(five_last_games))



@app.route("/profil")
def my_profile():
    if 'username' in session :
        player = session['username'] # on récupère l'identité de l'utilisateur
        return profile(player)
    else :
        return redirect(url_for("error", message = "Vous n'êtes pas connecté."))
            


@app.route("/decks_utilises")
def form_deck_results():
    return render_template("deck_utilises.html")



@app.route("/formulaire_decks_partie", methods = ['get', 'post'])
def used_decks():
    deck1 = request.form.get("deck1", None)
    deck2 = request.form.get("deck2", None)

    with db.connect() as conn:
        with conn.cursor() as cur:

            decks = [deck1, deck2]

            for deck in decks:
                cur.execute("SELECT titre, idd, pseudo FROM deck WHERE idd = %s", (deck, ))
                verif = cur.fetchone()
                if not verif :
                    return redirect(url_for("error", message = "Mauvais idD de deck(s). Veuillez réessayer."))

            # retour à traiter_resultat
            return game_results(decks)
            


@app.route("/resultat_partie", methods = ['get', 'post'])
def form_results():
    return render_template("resultat_partie.html")



@app.route("/traiter_resultat", methods = ['get', 'post'])
def game_results(decks=None, players=None):
    
    if not decks :
        player1 = request.form.get("username1", None)
        player2 = request.form.get("username2", None)

        if player1 == player2:
            return redirect(url_for("message", message = "Un joueur ne peut pas jouer contre lui-même."))

        players = [player1, player2]
        session["players"] = players

        with db.connect() as conn:
            with conn.cursor() as cur:

                for player in players:
                    cur.execute("SELECT pseudo FROM utilisateur WHERE pseudo = %s", (player, ))
                    verif = cur.fetchone()
                    if not verif :
                        return redirect(url_for("error", message = "Un des deux utilisateurs entrés n'existe pas (ou les deux). Veuillez réessayer."))
                
                return redirect(url_for("form_deck_results"))

    if "players" not in session :
        return redirect(url_for("error", message = "Un problème est survenu. (Saut d'URL ?)"))


    if any(pseudo is not None for pseudo in session["players"]):
        # vérification des données entrées

        with db.connect() as conn:
            with conn.cursor() as cur:
                players_verif = []
                for deck in decks :
                    cur.execute("SELECT pseudo FROM deck WHERE idd = %s", (deck, ))
                    players_verif.append(cur.fetchone())

                for i in range(2):
                    if session["players"][i] != players_verif[i].pseudo :
                        return redirect(url_for("error", message = "Un des deux joueurs (si ce n'est les deux) a rentré un deck qui ne lui appartient pas."))

                session.pop("players")

                    

        # insérer les données dans la base
        if decks and players_verif:

            with db.connect() as conn:
                with conn.cursor() as cur:
                    
                    # time dans timestamp
                    local_time = time.localtime()
                    heure = local_time.tm_hour
                    minute = local_time.tm_min
                    seconde = local_time.tm_sec
                    if seconde < 10:
                        seconde = "0"+str(seconde)
                    annee = local_time.tm_year
                    mois = local_time.tm_mon
                    jour = local_time.tm_mday
                    current_time = str(annee)+"-"+str(mois)+"-"+str(jour)+" "+str(heure)+":"+str(minute)+":"+str(seconde)
                    cur.execute("INSERT INTO timestamp(time) VALUES(%s)", (current_time,))

                    # deckv et deckp dans combat
                    cur.execute("INSERT INTO combat VALUES(%s, %s)", (int(decks[0]), int(decks[1])))
                    #print("Combat inséré") # debug
            
            # tout s'est bien passé
            return redirect(url_for("message", message = "Données de jeu enregistrées."))
    
    return redirect(url_for("error", message = "404 :/"))



@app.route("/achat_carte", methods = ['post', 'get'])
def buying():
    """
    La logique de cette fonction est certainement simplifiable, cependant elle fonctionne (^-^)'
    """
    
    # bouton pour acheter une carte
    trigger = request.form.get("declencheur", True)

    # booléen pour retirer une UAV lorsque l'achat a été fait
    depense_effectuee = False

    if trigger and "username" in session:
        
        with db.connect() as conn:
            with conn.cursor() as cur:
                
                # vérifier que le joueur a assez d'UAV
                cur.execute("SELECT nb_uav FROM utilisateur WHERE pseudo = %s", (session["username"], ))
                nb_uav = cur.fetchone().nb_uav
                print("nb_uav", nb_uav) # debug
                
                if nb_uav < 1 :
                    return redirect(url_for("message", message = "Vous n'avez pas assez d'UAV pour acheter une carte."))
                else :
                    depense_effectuee = True
                
                # tirer une carte au hasard à donner au joueur
                cur.execute("SELECT count(*) as cpt FROM carte")
                nb_card = cur.fetchone()
                cur.execute("SELECT nomc FROM carte")
                nomCs = cur.fetchall()
                carte_hasard = nomCs[randint(0, nb_card.cpt-1)]
                cur.execute("SELECT * FROM carte WHERE nomc = %s", (carte_hasard.nomc, ))
                card = cur.fetchone()


                # créer un deck spécial pour les achats afin que la carte apparaissent dans la collection
                # vérifions l'existence de ce deck, s'il existe ajouter la carte seulement, s'il n'existe pas le créer et ajouter la carte également

                premier_achat = False # est-ce le premier achat du joueur ? 
                cur.execute("SELECT * FROM deck NATURAL JOIN contient WHERE pseudo = %s AND titre LIKE \'__purchase%%\' AND titre LIKE \'%%__\'", (session["username"], ))
                decks = cur.fetchall()

                # si oui créer un deck spécial pour cet achat
                if not decks or len(decks) <= 0 :
                    premier_achat = True

                # si non récupérer le deck contenant les achats de ce joueur
                if not premier_achat :
                    cur.execute("""
                                SELECT idd, titre 
                                FROM deck NATURAL JOIN contient 
                                WHERE pseudo = %s 
                                AND titre LIKE \'__purchase%%\' 
                                AND titre LIKE \'%%__\' 
                                """, (session["username"], ))
                    
                    info_deck_d_achat = cur.fetchone()
                    nb_deck = info_deck_d_achat.idd
                    titre_achat = info_deck_d_achat.titre

                if decks : # donc il y a un deck déjà créé pour contenir les achats
                    cur.execute("""
                                SELECT * 
                                FROM deck NATURAL JOIN contient 
                                WHERE pseudo = %s 
                                AND titre LIKE \'__purchase%%\' 
                                AND titre LIKE \'%%__\' AND nomc = %s
                                """, (session["username"], carte_hasard.nomc, ))
                    
                    decks = cur.fetchall()

                    if len(decks) > 0 :
                        cur.execute("UPDATE contient SET quantite = quantite + 1 WHERE nomc = %s AND idd = %s", (card.nomc, decks[0].idd, ))
                    else :
                        
                        cur.execute("INSERT INTO contient(nomc, idd, quantite) VALUES(%s, %s, %s)", (carte_hasard.nomc, nb_deck, 1, ))


                if premier_achat :
                    # serial fait maison (lol)
                    cur.execute("SELECT count(*) as cpt FROM deck") # cur.execute("SELECT MAX(idd) FROM deck") # c'est peut-être mieux ?
                    nb_deck = cur.fetchone().cpt + 1 

                    # création d'un deck contenant toutes les cartes achetées
                    cur.execute("INSERT INTO general(idg, idd, nomc) VALUES(1, %s, 'Zephyrion')", (nb_deck, ))

                    titre_achat = "__purchase" + str(nb_deck) + "__"
                    #print(titre_achat) # debug
                
                    cur.execute("INSERT INTO deck(idd, titre, idg, pseudo) VALUES(%s,%s,%s,%s)", (nb_deck, titre_achat, 1, session['username'], ))
                    cur.execute("INSERT INTO contient(nomc, idd, quantite) VALUES(%s, %s, %s)", (carte_hasard.nomc, nb_deck, 1, ))
                    

                session['card'] = card

                if depense_effectuee:
                    cur.execute("UPDATE utilisateur SET nb_uav = nb_uav - 1 WHERE pseudo = %s", (session["username"], ))

    if "card" in session:
        card = session["card"]
        session.pop("card")

    return render_template("achat_carte.html", card = card)



@app.route("/collection", methods = ['post', 'get'])
def collection():
    if 'username' in session :

        player = session['username'] # on récupère l'identité de l'utilisateur

        with db.connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT DISTINCT nomc, valeur_attaque, valeur_defense, quantite FROM deck NATURAL JOIN contient NATURAL JOIN carte WHERE pseudo = %s and quantite > 0 ORDER BY nomc", (player, ))
                cards = cur.fetchall()

        return render_template("collection.html", player = player, cards = cards)
    
    else :
        return redirect(url_for("error", message = "Vous n'êtes pas connecté."))
            


@app.route("/decks")
def decks_menu():
    return render_template("deck/decks.html")



@app.route("/mes_decks")
def mes_decks() :
    try:
        if "username" not in session :
            return redirect(url_for("error", message = "Vous n'êtes pas connecté."))

        utilisateur_connecte = session["username"]

        if not utilisateur_connecte:
            return redirect(url_for('connexion'))

        with db.connect() as conn:
            with conn.cursor() as cur :
                cur.execute("""
                            SELECT d.titre
                            FROM deck d 
                            WHERE d.pseudo = %s
                            EXCEPT
                            SELECT titre
                            FROM deck
                            WHERE titre LIKE \'__purchase%%\' 
                            AND titre LIKE \'%%__\';
                            """, (utilisateur_connecte,))
                mes_decks = cur.fetchall()
        return render_template("deck/mes_decks.html", mes_decks=mes_decks)
    
    except Exception as e:
        print(f"Erreur lors de la récupération des decks de l'utilisateur: {e}")
        return redirect(url_for("error", message = "Erreur lors de la récupération des decks de l'utilisateur.")), 500
    


@app.route("/deck_info")
def deck_info():
    try:
        with db.connect() as conn:
            with conn.cursor() as cur:
                # Récupérer les informations générales de tous les decks
                cur.execute("""
                            SELECT d.idd, d.titre, d.strategie, d.pseudo, g.nomC 
                            FROM deck d LEFT JOIN general g ON d.idG = g.idG
                            EXCEPT
                            SELECT d.idd, d.titre, d.strategie, d.pseudo, g.nomc 
                            FROM deck d LEFT JOIN general g ON d.idG = g.idG
                            WHERE (titre LIKE \'__purchase%%\' 
                            AND titre LIKE \'%%__\')
                            OR titre LIKE \'%% - copie%%\'; 
                            """)
                decks = cur.fetchall()

                all_decks_info = []

                for deck in decks:
                    # Récupérer les cartes pour chaque deck
                    cur.execute("""
                                SELECT c.nomC, m.couleur, t.nomT, c.valeur_attaque, c.valeur_defense
                                FROM carte c 
                                JOIN contient co ON c.nomC = co.nomC
                                JOIN deck d ON d.idd = co.idd
                                JOIN coute cte ON cte.nomC = c.nomC
                                JOIN mana m ON cte.idMana = m.idMana
                                JOIN appartient a ON a.nomC = c.nomC
                                JOIN type t ON t.idType = a.idType
                                where co.idd = %s
                                ORDER BY cte.prix; 
                                """, (deck[0],))
                    cartes = cur.fetchall()

                    # Récupérer les statistiques pour chaque deck
                    cur.execute("""
                                SELECT co.nomC AS carte, co.idd AS deck, 
                                SUM((c.deckV = d.idd)::int) AS victoires, 
                                SUM((c.deckP = d.idd)::int) AS defaites
                                FROM contient co 
                                JOIN deck d ON co.idd = d.idd
                                LEFT JOIN combat c ON d.idd = c.deckV OR d.idd = c.deckP
                                WHERE d.idd = %s 
                                GROUP BY co.nomC, co.idd
                                ORDER BY co.idd, co.nomC; 
                                """, (deck[0],))
                    stats = cur.fetchall()

                    stats_cartes = {stat[0]: {"victoires": stat[2] or 0, "defaites": stat[3] or 0} for stat in stats}

                    deck_info = {
                        "idd": deck[0],
                        "titre": deck[1],
                        "strategie": deck[2],
                        "pseudo": deck[3],
                        "general": deck[4],
                        "cartes": [],
                        "stats": {
                            "victoires": sum(stat[2] or 0 for stat in stats),
                            "defaites": sum(stat[3] or 0 for stat in stats)
                        }
                    }

                    cartes_sorted = sorted(cartes, key=lambda x: x[0])
                    grouped_cartes = groupby(cartes_sorted, key=lambda x: x[0])

                    for c in grouped_cartes:
                        types = set()
                        couts = set()
                        c_lst = list(c[1])
                        for carte in c_lst: 
                            types.add(carte[2])  
                            couts.add(carte[1])  
                        types_str = ", ".join(types)  
                        couts_str = ", ".join(couts)  

                        victoires = stats_cartes.get(c[0], {}).get("victoires", 0)
                        defaites = stats_cartes.get(c[0], {}).get("defaites", 0)

                        deck_info["cartes"].append({
                            "nomC": c[0],
                            "cout": couts_str,  
                            "types": types_str,  
                            "attaque": c_lst[0][3],  
                            "defense": c_lst[0][4],  
                            "victoires": victoires,
                            "defaites": defaites
                        })

                    all_decks_info.append(deck_info)

        return render_template("deck/deck_info.html", all_decks=all_decks_info)

    except Exception as e:
        print(f"Erreur lors de la récupération des informations du deck : {e}")
        return redirect(url_for("error", message = "Erreur 500 :/ Erreur lors de la récupération des informations du deck.")), 500



@app.route("/copie_effectuee")
def copie_effectuee() :
    return redirect(url_for("message", message = "Copie effectuée avec succès !"))



@app.route("/copier_deck/<int:deck_id>", methods=["POST"])
def copier_deck(deck_id):
    try:
        with db.connect() as conn:
            with conn.cursor() as cur:
                # Récupérer les informations du deck à copier
                cur.execute("SELECT * FROM deck WHERE idd = %s", (deck_id,))
                deck = cur.fetchone()

                # si le deck n'est pas alors on envoie un message d'erreur
                if not deck :
                    return redirect(url_for("error", message = "Erreur 404 :/ Deck non trouvé.")), 404
                
                if "username" not in session :
                    return redirect(url_for("error", message = "Vous n'êtes pas connecté.")), 404
                
                # un serial fait maison (O.O)
                cur.execute("SELECT MAX(idd) FROM deck")
                last_id = cur.fetchone()[0]
                new_deck_id = last_id + 1 if last_id is not None else 1  

                base_title = deck[1]  
                suffix = 1
                new_title = f"{base_title} - copie{suffix}"

                while True:
                    cur.execute("SELECT COUNT(*) FROM deck WHERE titre = %s", (new_title,))
                    count = cur.fetchone()[0]
                    if count == 0: 
                        break
                    suffix += 1  
                    new_title = f"{base_title} - copie{suffix}"

                #print(f"Le nouvel ID pour le deck copié : {new_deck_id}, Nouveau titre : {new_title}")  # Affichez l'ID et le titre # debug


                ### insérer dans la base de données les decks copiés chez l'utilisateur les copiant

                # récupération de quelques informations pour les insertions
                cur.execute("""
                    SELECT nomC, quantite FROM contient WHERE idd = %s
                """, (deck_id,))
                cartes = cur.fetchall()

                # ajouter le général du deck
                cur.execute("""
                            INSERT INTO general(idg, idd, nomc)
                            VALUES(%s, %s, %s)
                            """, (deck[3], new_deck_id, cartes[0][0]))

                # créer le deck
                cur.execute("""
                    INSERT INTO deck (idd, titre, strategie, idG, pseudo)
                    VALUES (%s, %s, %s, %s, %s)
                """, (new_deck_id, new_title, deck[2], deck[3], session["username"]))

                # pour chaque carte présente dans le deck, les remettre dans le deck nouvellement créer
                for carte in cartes:
                    cur.execute("""
                        INSERT INTO contient (nomC, idd, quantite) VALUES (%s, %s, %s)
                    """, (carte.nomc, new_deck_id, carte.quantite,))

                conn.commit()

            return redirect(url_for("copie_effectuee"))

    except Exception as e:
        print(f"Erreur lors de la copie du deck : {e}")
        return redirect(url_for("error", message = "Erreur 500 :/ Erreur lors de la récupération des informations du deck.")), 500



# cartes répétées quand il appartient à plusieurs types
@app.route("/construction_deck", methods=["GET", "POST"])
def construction_deck():
    if "username" not in session:
        return redirect(url_for("connexion"))
    
    try:
        # Initialiser les variables
        nom_carte = ""
        type_carte = ""
        couleur_mana = ""
        general_nom = None  # Le général sélectionné
        general_couleurs = set()  # Les couleurs du général
        deck_cartes = []  # Liste des cartes actuellement dans le deck
        
        # Si on est en POST, traiter les informations du formulaire
        if request.method == "POST":
            nom_carte = request.form.get("nom_carte")
            type_carte = request.form.get("type_carte")
            couleur_mana = request.form.get("couleur_mana")
            general_nom = request.form.get("general")  # Récupérer le nom du général
            
            # Vérifier si le général est sélectionné
            if general_nom:
                # Récupérer les couleurs du général
                query_general = """
                    SELECT m.couleur 
                    FROM carte c
                    JOIN coute ct ON c.nomC = ct.nomC
                    JOIN mana m ON ct.idMana = m.idMana
                    WHERE c.nomC = %s
                """
                with db.connect() as conn:
                    with conn.cursor() as cur:
                        cur.execute(query_general, (general_nom,))
                        general_couleurs = set(row[0] for row in cur.fetchall())
            
            # Construction de la requête pour la recherche des cartes
            query = """
                SELECT c.nomC, c.valeur_attaque, c.valeur_defense, m.couleur, t.nomT 
                FROM carte c
                JOIN coute ct ON c.nomC = ct.nomC
                JOIN mana m ON ct.idMana = m.idMana
                JOIN appartient a ON c.nomC = a.nomC
                JOIN type t ON a.idType = t.idType
                WHERE 1=1
            """
            
            params = []
            if nom_carte:
                query += " AND c.nomC ILIKE %s"
                params.append(f"%{nom_carte}%")
            if type_carte:
                query += " AND t.nomT ILIKE %s"
                params.append(f"%{type_carte}%")
            if couleur_mana:
                query += " AND m.couleur ILIKE %s"
                params.append(f"%{couleur_mana}%")
            
            # Exécuter la requête
            with db.connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(query, params)
                    cartes = cur.fetchall()
            
            # Si un général est sélectionné, vérifier les couleurs des cartes par rapport au général
            if general_nom:
                deck_cartes = []
                for carte in cartes:
                    # Récupérer les couleurs de la carte
                    query_couleurs = """
                        SELECT m.couleur 
                        FROM coute ct
                        JOIN mana m ON ct.idMana = m.idMana
                        WHERE ct.nomC = %s
                    """
                    with db.connect() as conn:
                        with conn.cursor() as cur:
                            cur.execute(query_couleurs, (carte[0],))
                            carte_couleurs = set(row[0] for row in cur.fetchall())
                    
                    # Vérifier si les couleurs de la carte sont compatibles avec celles du général
                    if carte_couleurs.issubset(general_couleurs):
                        deck_cartes.append(carte)
            else:
                # Si aucun général n'est sélectionné, afficher toutes les cartes correspondant aux critères
                deck_cartes = cartes
        
        # Retourner la page avec les cartes du deck sans limiter le nombre à 16 pour la recherche
        return render_template("deck/construction_deck.html", cartes=deck_cartes, general=general_nom, general_couleurs=general_couleurs)

    except Exception as e:
        print(f"Erreur lors de la construction du deck : {e}")
        return redirect(url_for("error", message="Erreur lors de la construction du deck."))

#todo : 
    #ajoute une fonctionalité pour ajt une carte dans un deck sélectionné si il respecte les règles 
    #la base doit être modifié aussi 


if __name__ == '__main__':
    hach_mdp()
    app.run()
    