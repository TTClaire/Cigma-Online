DROP TABLE IF EXISTS carte CASCADE;
DROP TABLE IF EXISTS type CASCADE;
DROP TABLE IF EXISTS mana CASCADE;
DROP TABLE IF EXISTS general CASCADE;
DROP TABLE IF EXISTS utilisateur CASCADE;
DROP TABLE IF EXISTS deck CASCADE;
DROP TABLE IF EXISTS modification CASCADE;
DROP TABLE IF EXISTS timestamp CASCADE;
DROP TABLE IF EXISTS appartient CASCADE;
DROP TABLE IF EXISTS coute CASCADE;
DROP TABLE IF EXISTS contient CASCADE;
DROP TABLE IF EXISTS combat CASCADE;
DROP TABLE IF EXISTS plus_moins CASCADE;
DROP VIEW IF EXISTS decks_legaux;
DROP VIEW IF EXISTS utilisation_cartes;
DROP VIEW IF EXISTS proportion;
DROP VIEW IF EXISTS meilleur_taux_victoire;


CREATE TABLE carte (
    nomC varchar(25) PRIMARY KEY, 
    valeur_attaque int CHECK (valeur_attaque BETWEEN 1 AND 10), 
    valeur_defense int CHECK (valeur_defense BETWEEN 1 AND 10)
); 

CREATE TABLE type (
    idType int PRIMARY KEY, 
    nomT varchar(25) 
); 

CREATE TABLE mana (
    idMana int PRIMARY KEY, 
    couleur varchar(25)
); 

CREATE TABLE utilisateur (
    pseudo varchar(25) PRIMARY KEY, 
    mail varchar(50) UNIQUE, 
    mdp varchar (60),   
    nb_uav numeric(4,2) CHECK (nb_uav BETWEEN 0.00 AND 99.99)
); 

CREATE TABLE deck (
    idd int PRIMARY KEY, 
    titre varchar(25) NOT NULL UNIQUE,
    strategie text, 
    idG int NOT NULL, 
    pseudo varchar(25)
); 

CREATE TABLE general (
    idG int, 
    idd int,
    nomC varchar(25),
    CONSTRAINT pk_general PRIMARY KEY (idG, idd)
); 

CREATE TABLE modification (
    idM int PRIMARY KEY, 
    idd int, 
    pseudo varchar(25),
    FOREIGN KEY (idd) REFERENCES deck(idd),
    FOREIGN KEY (pseudo) REFERENCES utilisateur(pseudo)
);

CREATE TABLE timestamp (
    idT serial PRIMARY KEY, 
    time timestamp
); 

CREATE TABLE appartient (
    nomC varchar(25), 
    idType int, 
    PRIMARY KEY (nomC, idType),
    FOREIGN KEY (nomC) REFERENCES carte(nomC),
    FOREIGN KEY (idType) REFERENCES type(idType)
); 

CREATE TABLE coute (
    nomC varchar (25), 
    idMana int,
    PRIMARY KEY (nomC, idMana), 
    prix numeric(4,2) CHECK (prix <> 0),
    FOREIGN KEY (nomC) REFERENCES carte(nomC),
    FOREIGN KEY (idMana) REFERENCES mana(idMana)
); 

CREATE TABLE contient (
    nomC varchar (25), 
    idd int, 
    quantite int,
    PRIMARY KEY (nomC, idd),
    FOREIGN KEY (nomC) REFERENCES carte(nomC),
    FOREIGN KEY (idd) REFERENCES deck(idd)
); 

CREATE TABLE combat (
    deckV int,
    deckP int, 
    idT serial, 
    PRIMARY KEY (deckV, deckP, idT),
    FOREIGN KEY (deckV) REFERENCES deck(idd),
    FOREIGN KEY (deckP) REFERENCES deck(idd),
    FOREIGN KEY (idT) REFERENCES timestamp(idT)
); 

CREATE TABLE plus_moins (
    idM int, 
    nomC varchar(25), 
    PRIMARY KEY (idM, nomC),
    quantite int CHECK (quantite IN (1, -1)), 
    FOREIGN KEY (nomC) REFERENCES carte(nomC),
    FOREIGN KEY (idM) REFERENCES modification(idM)
); 

-- insertion des données pour la table carte -- 
INSERT INTO carte (nomC, valeur_attaque, valeur_defense) VALUES 
('Aetheris', 8, 5),
('Elentir', 6, 7),
('Lynx', 3, 9),
('Ragnar', 8, 6),
('Hades', 10, 5),
('Phoenix', 10, 8),
('Valkyrie', 5, 2),   
('Thalion', 4, 9),      
('Athena', 3, 1),
('Zyros', 6, 4),
('Ravenyln', 1, 4), 
('Cinder', 2, 7),
('Asher', 4, 5),
('Isis', 3, 3),
('Zeus', 9, 8),
('Etherios', 7, 6),
('Phantasia', 8, 1),
('Imperium', 6, 2),
('Equinox', 10, 10),
('Tempester', 7, 3),
('Dreadnox', 5, 5), 
('Zephyrion', 8, 3),
('Ignia', 8, 7),
('Cursedone', 6, 1),
('Fenris', 1, 4),
('Shadowfang', 4, 8),  
('Lumina', 9, 6),
('Abyssion', 7, 4),
('Eclipse', 6, 9),
('Infernia', 8, 6),
('Solaria', 5, 5),
('Grimthorn', 2, 8),
('Aurelion', 7, 10),
('Vortex', 6, 3),
('Thundris', 9, 7),
('Glaciera', 8, 9),
('Pyros', 10, 4),
('Sylvaris', 3, 6),
('Duskblade', 5, 9),
('Nocturnis', 2, 5),
('Draconis', 10, 9),
('Oblivion', 9, 5),
('Cryonix', 7, 2),
('Mysteria', 6, 8),
('Seraphina', 4, 7),
('Nebulon', 9, 3);


-- insertion des données pour la table type --
INSERT INTO type (idType, nomT) VALUES 
(1, 'Guerrier'), 
(2,'Mage'),
(3, 'Elfe'),
(4, 'Roi'),
(5, 'Rodeur'),
(6, 'Paladin'),
(7, 'Demon'),
(8, 'Dragon'),
(9, 'Samourai'),
(10, 'Viking'),
(11,'Druide'),
(12,'Seigneur'),
(13, 'Dieu'),
(14, 'Chevalier'),
(15, 'Oracle'),
(16, 'Sorcier'),
(17, 'Hybride'),
(18, 'Nain'),
(19, 'Chasseur'),
(20, 'Gardien'),
(21, 'Ange'),
(22, 'Ghoul'),
(23, 'Titan'),
(24, 'Humain'),
(25, 'Berserker');


-- insertion des données pour la table mana --
INSERT INTO mana (idMana, couleur) VALUES 
(1, 'jaune'),
(2, 'bleu'),
(3, 'noir'),
(4, 'rouge'),
(5, 'vert'); 


-- insertion des données pour la table utilisateur --   
INSERT INTO utilisateur (pseudo, mail, mdp, nb_uav) VALUES
('thunderFury', 'amaddern0@blogs.com', 'oJ7<F', 12.34),
('alequesne1', 'ehaet1@ocn.ne.jp', 'rB6+E)mIxC', 5.67),
('rquakley3', 'bomoylane3@sohu.com', 'kQ6jj}E', 21.50),
('acer99', 'neskriett6@wired.com', 'bI8zbCBU/', 11.35),
('xylon', 'mtwist4@soundcloud.com', 'sM0o!L@', 65.00),
('shadowy', 'nburgesc@mac.com', 'rR8e@m%c', 74.23),
('mystics', 'dchmarnyj@flavors.me', 'bE9ES$Zm<K', 4.20),
('kaze-ee', 'sdrinkale8@upenn.edu', 'wI7jpQaQ+', 10.01),
('dgazeyi', 'kbrooki@pagesperso-orange.fr', 'cY3#l', 0.00),
('kiraa1', 'thaye1@google.com', 'nR1$Q''/Y', 1.25),
('luxnight', 'rshearmerf@huffingtonpost.com', 'qL8x&o', 93.40),
('orionBlaze', 'soriont1@ocn.ne.jp', 'rB6+E)mIxC', 99.99),
('hunterix', 'joaanna_ui@gmail.com', 'jG5Do', 56.04),
('darknight', 'cebdin9@macromedia.com', 'qC6!|$E', 17.75),
('clarry115', 'rclarsonf@sbwire.com', 'tO7%rA', 2.30),
('reyAzikiel', 'rklausen7@ezinearticles.com', 'qZ5M57&', 6.99),
('skylar24', 'jstranahan2@newsvine.com', 'pI9j9d', 32.90),
('infernoV', 'infernogamer@hotmail.fr', 'cugswvvj52', 74.80),
('narniaOO', 'nyraG@yahoo.com', 'lugybSc23', 44.99), 
('lysshere', 'lalans2@oracle.com', 'cA2Ohu0', 50.00); 


-- insertion des données pour la table deck --
INSERT INTO deck (idd, titre, strategie, idG, pseudo) VALUES 
(1,'Tresor', 'Axé sur accumation de ressources et pouvoirs : basez vous sur une construction lente mais solide!', 5, 'hunterix'),
(2,'Anima', 'Réunissez les cartes des créatures spirituelles, récupérez des points de vie!', 13, 'mystics'),
(3,'Luxe', 'Deck centré sur opulence et contrôle, dominez les adversaires avec des cartes puissantes et couteuses.', 10, 'infernoV'),
(4, 'Sphere', 'Manipulez les zones du jeu avec des cartes adaptées.', 1, 'luxnight'),
(5, 'Legende', 'Deck épique composé de créatures légendaires et héros uniques : exploitez la puissance totale des cartes rares!', 9, 'xylon'),
(6, 'Arcane', 'Jouez sur le combo des cartes magiques!', 12, 'thunderFury'),
(7, 'Celeste', 'Surclassez vos adversaires avec une armée céleste imbattable!', 4, 'shadowy'),
(8, 'Legacy', 'Il faut avoir une connaissance et clarté solide sur les cartes héréditaires. Unissez les liens!', 8, 'kaze-ee'),
(9, 'Mythique', 'Dominez le terrain avec une armée de monstres mythiques!', 7, 'lysshere'),
(10, 'Flamme', 'Infligez des dégats rapides et constants.', 14, 'acer99'),
(11, 'Ethere', 'Créez des leurres, soyez insaisissable et difficile à cibler.', 15, 'reyAzikiel'),
(12, 'Element', 'Jouez avec les cartes de pouvoirs des quatres éléments.', 2, 'rquakley3'),
(13, 'MatrixMania', 'Créez une synchronie de cartes complexes et inimaginables.', 6, 'orionBlaze'),
(14, 'Enigma', 'Restez enigmatiques, utilisez des cartes mystérieuses et imprévisibles!', 11, 'darknight'),
(15, 'Odyssee', 'Explorez et observez! Construisez une victoire progressive!', 3, 'alequesne1'); 


-- insertion des données pour la table general --
INSERT INTO general (idG, idd, nomC) VALUES 
(1, 4, 'Zephyrion'), 
(2, 12, 'Cinder'), 
(3, 15, 'Zyros'), 
(4, 7, 'Athena'), 
(5, 1, 'Ragnar'), 
(6, 13, 'Zeus'), 
(7, 9, 'Phantasia'), 
(8, 8, 'Fenris'), 
(9, 5, 'Aetheris'), 
(10, 3, 'Isis'), 
(11, 14, 'Ravenyln'), 
(12, 6, 'Hades'), 
(13, 2, 'Thalion'), 
(14, 10, 'Ignia'), 
(15, 11, 'Tempester'); 


-- insertion des données pour la table modification -- 
INSERT INTO modification (idM, idd, pseudo) VALUES 
(1, 7, 'kiraa1'),
(2, 1, 'luxnight'),
(3, 2, 'skylar24'),
(4, 9, 'narniaOO'); 


-- insertion des données pour la table timestamp --
INSERT INTO timestamp (time) VALUES 
('2024-01-10 08:00:00'),
('2024-01-15 09:15:00'),
('2024-03-20 10:00:00'),
('2024-03-21 10:15:00'),
('2024-05-30 11:30:00'),
('2024-06-05 11:45:00'),
('2024-07-10 12:00:00'),
('2024-07-15 12:15:00'),
('2024-09-20 14:00:00'),
('2024-10-25 14:15:00'),
('2024-11-01 10:30:00'),
('2024-11-16 10:45:00'),
('2024-12-05 15:00:00'),
('2024-12-15 15:15:00'),
('2024-12-31 16:00:00'),
('2024-05-30 11:55:00'),
('2024-06-05 00:45:00'),
('2024-09-20 14:30:00'),
('2024-10-27 18:15:00'),
('2024-10-01 21:00:00');


-- insertion des données pour la table appartient --
INSERT INTO appartient (nomC, idType) VALUES 
('Aetheris', 1),   
('Elentir', 2),    
('Elentir', 15),   
('Lynx', 3),       
('Lynx', 2),       
('Ragnar', 4),     
('Ragnar', 12),    
('Hades', 13),     
('Phoenix', 8),    
('Valkyrie', 9),  
('Valkyrie', 1),   
('Thalion', 10),   
('Thalion', 25),   
('Athena', 13),    
('Athena', 1),     
('Zyros', 6),      
('Zyros', 9),      
('Ravenyln', 24),  
('Ravenyln', 15),  
('Cinder', 17),    
('Cinder', 7),     
('Cinder', 23),    
('Asher', 1),      
('Isis', 3),       
('Isis', 2),       
('Isis', 21),      
('Zeus', 13),      
('Etherios', 19),  
('Phantasia', 12), 
('Imperium', 5),   
('Equinox', 25),   
('Tempester', 17), 
('Tempester', 24), 
('Tempester', 22), 
('Dreadnox', 10),  
('Zephyrion', 8), 
('Zephyrion', 20), 
('Ignia', 7),      
('Ignia', 20),     
('Cursedone', 16),
('Cursedone', 15), 
('Fenris', 21),
('Shadowfang', 16),  
('Lumina', 21),
('Lumina', 15),
('Abyssion', 7),
('Abyssion', 4),
('Eclipse', 12),
('Infernia', 8),
('Solaria', 2),
('Grimthorn', 4),
('Aurelion', 15),
('Vortex', 17),
('Thundris', 22),
('Glaciera', 2),
('Pyros', 5),
('Sylvaris', 24),
('Duskblade', 1),
('Nocturnis', 9),
('Draconis', 11),
('Oblivion', 18),
('Cryonix', 22),
('Mysteria', 3),
('Mysteria', 2),
('Seraphina', 15),
('Seraphina', 24),
('Nebulon', 14),
('Nebulon', 20);


-- insertion des données pour la table coute --
INSERT INTO coute (nomC, idMana, prix) VALUES 
('Aetheris', 1, 3.00),
('Aetheris', 5, 2.00),
('Elentir', 2, 2.50),
('Lynx', 5, 1.80),
('Ragnar', 4, 8.30), 
('Ragnar', 3, 3.00),
('Hades', 3, 4.00), 
('Phoenix', 4, 5.50), 
('Valkyrie', 1, 3.20), 
('Thalion', 5, 2.10), 
('Athena', 2, 1.60),
('Athena', 1, 1.75),
('Zyros', 3, 3.80), 
('Zyros', 2, 4.20), 
('Zyros', 1, 2.00), 
('Ravenyln', 1, 2.20),
('Cinder', 4, 2.70),
('Cinder', 1, 2.70),
('Asher', 5, 2.00), 
('Isis', 2, 1.50), 
('Zeus', 3, 7.20), 
('Zeus', 5, 4.00),
('Zeus', 1, 3.00), 
('Etherios', 1, 10.50), 
('Phantasia', 4, 3.00),
('Phantasia', 5, 5.00),
('Imperium', 2, 3.60),
('Equinox', 5, 5.00),
('Equinox', 4, 3.00),
('Tempester', 3, 20.50),
('Dreadnox', 4, 3.30),
('Zephyrion', 5, 3.00),
('Zephyrion', 2, 3.00),
('Ignia', 4, 4.00),
('Ignia', 3, 3.00), 
('Cursedone', 2, 2.10),
('Fenris', 3, 1.90),
('Shadowfang', 4, 3.10),  
('Lumina', 2, 6.00),
('Abyssion', 5, 4.65),
('Eclipse', 1, 1.10),
('Infernia', 3, 4.50),
('Solaria', 5, 5.00),
('Grimthorn', 4, 3.85),
('Aurelion', 1, 0.15), 
('Vortex', 1, 4.12),
('Thundris', 3, 2.50),
('Glaciera', 2, 2.99),
('Pyros', 3, 4.40),
('Sylvaris', 4, 0.60),
('Duskblade', 5, 1.99),
('Nocturnis', 4, 5.00),
('Draconis', 3, 3.75),
('Oblivion', 1, 5.10),
('Cryonix', 4, 2.20),
('Mysteria', 2, 1.95),
('Seraphina', 5, 5.20),
('Nebulon', 3, 2.33); 


-- insertion des données pour la table contient -- 
INSERT INTO contient (nomC, quantite, idd) VALUES 
('Lynx', 1, 2),
('Thalion', 1, 2), 
('Elentir', 1, 3), 
('Isis', 1, 3),
('Ignia', 2, 10),
('Dreadnox', 1, 10), 
('Phantasia', 1, 9),
('Equinox', 1, 9),
('Asher', 1, 4), 
('Zephyrion', 1, 4), 
('Cinder', 1, 12), 
('Phoenix', 1, 12), 
('Ravenyln', 1, 14),
('Valkyrie', 1, 14),
('Etherios', 1, 14), 
('Athena', 1, 7), 
('Imperium', 1, 7), 
('Zyros', 1, 15),
('Cursedone', 1, 15),
('Ragnar', 1, 1), 
('Zeus', 1, 13), 
('Fenris', 1, 8),
('Aetheris', 1, 5), 
('Hades', 1, 6),
('Tempester', 1, 11),
('Shadowfang', 1, 12),  
('Lumina', 1, 3),
('Lumina', 1, 15),
('Abyssion', 1, 9),
('Abyssion', 1, 13),
('Eclipse', 1, 14),
('Infernia', 1, 6),
('Solaria', 1, 2),
('Grimthorn', 1, 10),
('Aurelion', 1, 15),
('Vortex', 1, 15),
('Thundris', 1, 15),
('Glaciera', 1, 7),
('Pyros', 1, 6),
('Sylvaris', 1, 12),
('Duskblade', 1, 9),
('Nocturnis', 1, 9),
('Draconis', 1, 13),
('Oblivion', 1, 7),
('Cryonix', 1, 10),
('Mysteria', 1, 4),
('Mysteria', 1, 3),
('Seraphina', 1, 4),
('Seraphina', 1, 13),
('Nebulon', 1, 1),
('Nebulon', 1, 6);


-- insertion des données pour la table combat --
INSERT INTO combat (deckV, deckP) VALUES 
(15, 9), 
(10, 12),
(7, 14),
(2, 3), 
(13, 12),
(9, 6),
(4, 3), 
(1, 2),
(10, 13),
(10, 4),
(10, 4),
(1, 3),
(9, 1),
(3, 4),
(2, 3),
(2, 10),
(2, 1),
(1, 2),
(12, 15),
(12, 10); 


-- insertion des données pour la table plus_moins --
INSERT INTO plus_moins (idM, nomC, quantite) VALUES 
(1, 'Imperium', -1),    
(2, 'Infernia', +1),    
(3, 'Duskblade', +1),     
(4, 'Nocturnis', -1);    


-- Contraintes sur les FK des tables deck et general -- 
ALTER TABLE deck
ADD CONSTRAINT fk_deck_gen FOREIGN KEY (idG, idd) REFERENCES general(idG, idd);

ALTER TABLE deck
ADD CONSTRAINT fk_deck_util FOREIGN KEY (pseudo) REFERENCES utilisateur(pseudo);

ALTER TABLE general
ADD CONSTRAINT fk_general_carte FOREIGN KEY (nomC) REFERENCES carte(nomC); 



/* Réponses aux demandes supplémentaires des clients : 

VUE N°1 : On souhaite connaître les cartes les plus jouées en proportion des decks où elle sont légales. */ 

-- Vue pour le calcul des decks légaux 
CREATE VIEW decks_legaux AS (
    SELECT c.nomC, COUNT(DISTINCT d.idd) AS nb_decks_legaux
    FROM carte c
    JOIN contient ct ON c.nomC = ct.nomC
    JOIN deck d ON ct.idd = d.idd
    JOIN general g ON d.idG = g.idG
    JOIN coute coCarte ON c.nomC = coCarte.nomC
    JOIN mana mCarte ON coCarte.idMana = mCarte.idMana
    JOIN coute coGeneral ON g.nomC = coGeneral.nomC
    JOIN mana mGeneral ON coGeneral.idMana = mGeneral.idMana
    WHERE mCarte.couleur IN 
    (
        SELECT mGeneral.couleur 
        FROM coute coGeneral
        JOIN mana mGeneral ON coGeneral.idMana = mGeneral.idMana
        WHERE coGeneral.nomC = g.nomC
    )
    GROUP BY c.nomC
); 

    
-- Vue pour le calcul des utilisations des cartes
CREATE VIEW utilisation_cartes AS (
    SELECT ct.nomC, COUNT(DISTINCT ct.idd) AS nb_utilisation
    FROM contient ct
    GROUP BY ct.nomC
); 

-- Vue pour le calcul de la proportion 
CREATE VIEW proportion AS (
    SELECT c.nomC, dl.nb_decks_legaux, uc.nb_utilisation, (uc.nb_utilisation * 1.0 / dl.nb_decks_legaux) AS proportion_utilisation
    FROM carte c
    JOIN decks_legaux dl ON c.nomC = dl.nomC
    JOIN utilisation_cartes uc ON c.nomC = uc.nomC
    WHERE dl.nb_decks_legaux > 0
    ORDER BY proportion_utilisation DESC, uc.nb_utilisation DESC
); 


/* VUE N°2 : On souhaite pour chaque combinaison de couleur, le général de cette combinaison de couleur ayant le meilleur taux de victoire. */ 
-- Vue pour le calcul du taux de victoire du général par combinaison de couleur
CREATE VIEW meilleur_taux_victoire AS (
    SELECT m.couleur, g.nomC AS general, SUM((c.deckV = d.idd)::int) / (COUNT(c.idT) * 1.0) AS taux_victoire
    FROM general g
    JOIN deck d ON g.idG = d.idG
    JOIN combat c ON c.deckV = d.idd
    JOIN coute co ON g.nomC = co.nomC
    JOIN mana m ON co.idMana = m.idMana
    GROUP BY m.couleur, g.nomC
);


/*
-- Général ayant le meilleur taux de victoire pour chaque combinaison de couleur
SELECT couleur, general, taux_victoire
FROM meilleur_taux_victoire mtv
WHERE taux_victoire = (
    SELECT MAX(taux_victoire)
    FROM meilleur_taux_victoire
    WHERE couleur = mtv.couleur
)
ORDER BY couleur, taux_victoire DESC;
*/