# Phase 1 

#### Les résultats : 
Un total de 88875 lignes dans ce fichier.
Chargées 88679 lignes.
Traité à part 196 lignes.

Exemple de mauvaise lignes car il contient 12 colonnesaux lieu de 11 requis (entre [ ]): 
 (876, ['10/1/2006 12:00', '', '', '', '', '0', '', '', '((EDITORIAL COMMENT ABOUT THE UFO PHENOMEN))  ufo+alien+reptiles', '10/30/2006', '0', '0'])

#### Ce que je pense : 
196 lignes mal formatées sur les 88875, c'est minime

# Phase 2 
#### Les résultats : 
Liste des 4 anomalies différentes 
-  '24:00' (datetime) : 1220 erreurs -> Source: Témoin (qui saisit minuit comme 24h)
- Backtick '`' (duration_seconds) : 3 erreurs -> Source: Service de transmission (bug technique d'échappement)
- Lettre 'q' (latitude) : 1 erreurs -> Source: Service de transmission (bug d'OCR ou géocodage)
- ???

#### Ce que je pense : 
Les erreurs présente sont "normal", soit humaine ou soit d'une erreur d'automatisation

# Phase 3 
#### Les résultats : 
Le commentaire contient l'un des mots ['hoax', 'fake', 'joke', 'prank', 'reflection', 'lol', 'parody', 'satire', 'spoof', 'troll', 'unbelievable', 'ridiculous', 'nonsense', 'fictitious', 'fabricated','false report']

Pour le rapport, le nombre de canulars détectés en fonction de la biblitohèque précédente est de 1061 lignes ce qui réprésente une proportion de 1.20% sur les lignes valides

#### Ce que je pense : 

Heureusement que nous OVNI existant pour bien éviter de rendre des bêtises pareil aux Conseils 👀

# Phase 4 
#### Les résultats : 

Sur 100 canulars réellement présents, le système en attrape 23
Sur 100 relevés que le système signale, ceux qui en sont vraiment: 1

#### Ce que je pense : 
Donc que 23 canulars  et un vrai canulars sur 100, c'est petit en % donnc pas mal je dirais

# Phase 5 

#### Les résultats : 

Si un modèle de la Phase 4 avait utilisé toutes les colonnes disponibles (notamment le texte), ses scores auraient été différents. Mais c'est une illusion due à *data leakage*

Voici l'analyse des colonnes utilisées si l'on prend l'ensemble des données d'un signalement :

| La colonne | Qui écrit cette information | À quel moment | Est-ce que cette personne savait déjà s'il s'agissait d'un canular |
| :--- | :--- | :--- | :--- |
| `comments` | Le témoin **ET** l'employé du Bureau | Le soir même (témoin) puis des semaines plus tard (employé) | **OUI.** L'employé qui traite le dossier ajoute souvent une note comme "*(NUFORC Note: Hoax)*" à la fin du texte. |
| `date_posted` | L'employé du Bureau | Lors de la publication sur le site | **OUI.** Il a déjà instruit et clôturé le dossier. |
| `duration_seconds` | Le capteur / Algorithme d'extraction | Au moment de l'ingestion | NON. |
| `latitude` / `longitude` | Le service de géocodage | À la réception des données | NON. |

Puisque les colonnes `comments` et `date_posted` contiennent des informations écrites après l'enquête par quelqu'un qui connaît déjà la réponse, elles répondent "OUI" à la 4ème question

#### Ce que je pense : 

**Comparaison des résultats (Avant / Après retrait des colonnes de triche) :**
- **Avant (Modèle avec fuite)** : Attrapés sur 100 : **100** | Vrais sur 100 : **100**
- **Après (Modèle corrigé)** : Attrapés sur 100 : **23** | Vrais sur 100 : **1**

**Explication de l'écart :**
Le premier chiffre n'avait pas le droit d'exister car le modèle lisait  les notes de l'employé du Bureau intégrées dans le texte, qui contenaient déjà la réponse de l'enquête ("hoax", "fake" etc). Le système ne prédisait rien, il trichait en lisant la conclusion humaine à l'avance 
Malinx noon ?


# Phase 6 
#### Les résultats : 

**Comparaison des taux de bonnes réponses (Accuracy) :**
- Score du système du stagiaire : **98.86%%**
- Score de notre vrai modèle : **~85.43%** *(varie selon l'entraînement)*

Le score du stagiaire est propre mais ne prouve rien puisque les canulars représentent que 1.20% des signalements. Répondre "non" assure près de 99% de bonnes réponses (probabilité)

#### Ce que je pense : 

Mon travail a été fait avec joie et bonne humeur. Le modèle du stagiaire à un rappel de 0% ce qui ne résout pas le problèmedu Bureau puisqu'il laisse passer les canulars.. Alors que le miens mérite plus car à un taux de rappel supérieur à 0 montrant que ça traque la cible demandée
Ca à un taux global de bonnes réponse plus faible mais fait le boulot !

# Phase 7 
#### Les résultats : 
Voici les quatres nombres dans l'ordre :
- Événements avec >1 témoin : 1102
- Maximum de témoins pour un seul événement : 19
- Relevés à cheval sur les deux côtés (découpe d'hier) : 947
- Les deux nombres de la nouvelle déocupe avant : 25 et après : 23

Les 19 témoins de l'événement se réprésent de cette manière :
 - Date: 2004-10-31 20:00:00 | Ville: tinley park | État: il | Durée: 0.0
 - Date: 2004-10-31 20:00:00 | Ville: tinley park | État: il | Durée: 900.0
 - Date: 2004-10-31 20:00:00 | Ville: tinley park | État: il | Durée: 0.0
 - Date: 2004-10-31 20:00:00 | Ville: tinley park | État: il | Durée: 1800.0 
 -...... et ça 19 fois

#### Ce que je pense : 
La triche est (théroiquement) à cze jour impossible, sauf s'il y'a anguille sous roche mais ce n'est pas le cas !

# Phase 8
#### Les résultats : 
J'ai utilisé la date de soumission du dossier au Bureau (`date_posted`) plutôt que la date de l'observation (`datetime`). Et voici les relevés réalisés:
- La date de coupure : 13/05/2012
- La relevé pour apprendre (Passé) : 70943 
- La relevé pour tester (Futur) : 17736

Concernant les canulars, voilà les données : 
- Proportion dans l'Apprentissage (avant mai 2012) : **1.24%**
- Proportion dans le Test (après mai 2012) : **1.01%**


#### Ce que je pense : 
Les deux proportions ne sont pas égales. Le taux de canulars identifiés a baissé après 2012. ça indique un changement dans la nature des données peut être dû à une évolution des comportements sur Internet ou à la mise en place d'un filtre de modération sur la plateforme à partir des années 2010.

le score de détection  dis que 
- Sur 100 canulars réellement présents, le système en attrape : 31
- Sur 100 relevés que le système signale, ceux qui en sont vraiment : 1

Décidément c'est pas mal

# Phase 9
#### Les résultats : 
Les 3 colonnes les plus trouées sont : [('country', 12365), ('state', 7409), ('duration_hours_min', 3017)]

Pour le prouver, j'ai mesuré la proportion de canulars selon si une case est laissée vide ou si elle est remplie, pour les trois colonnes comportant le plus de trous :

| Colonne trouée | Proportion de canulars si la case est VIDE | Proportion de canulars si la case est REMPLIE |
| :--- | :--- | :--- |
| **country** | **1.50** % | **1.15** % |
| **State** | **1.61** % | **1.16** % |
| **duration_hours_min** | **2.78** % | **1.14** % |

#### Ce que je pense : 

Traitement fait : 
Pour les catégories textuelles (comme le pays), on remplace la case vide par le mot `"INCONNU"`. Pour les données numériques (comme la durée), on remplace par `0` mais on ajoute une nouvelle colonne binaire au tableau.

En quoi cela ne détruit pas ce qu'on vient de mesurer :
Remplacer le trou par la mention `"INCONNU"` (ou ajouter une colonne binaire dédiée) permet de conserver le modèle intact tout en lui laissant la possibilité d'apprendre que l'absence même de l'information d'origine est un comportement suspect


# Phase 10
#### Les résultats : 

La proportion de canulars dans chacune des parties est de 1.20%
La démonstration à comme relevé reçu : [nan, 48.8566, 2.3522]
et à une prédiction de non canular

#### Ce que je pense :
La chaîne bouche le trou en utilisant la médiane qu'elle a apprise en interne, signale la case vide, puis déclenche le modèle. Prédiction finale : **NON CANULAR** ! Pas mal ça

# Phase 11
#### Les résultats : 
Il y'a un reste inutilisable de 7078 lignes avec 23 contradictions par rapport au texte. 
La durée médiane corigée est de 180 secondes pour un relevé annonçant supérieur à 1 jour de 204 !

--- Les 3 durées les plus longues (Aberrations) ---
97836000.0 sec -> Texte écrit : '31 years'
82800000.0 sec -> Texte écrit : '23000hrs'
66276000.0 sec -> Texte écrit : '21 years'

--- Preuve de contradiction ---
La machine disait : 0.0 sec
Le témoin a écrit : '3months'
On a corrigé à : 7776000.0 sec

#### Ce que je pense :
Une observation ininterrompue au dessus d'une ville dépassant 1 semaine est on peut dire une faute de frappe et non un événement OVNI exploitable !
Au lieu de supprimer les lignes et perdre les coordonnées du témoin, autant passé les valeurs en `NaN`. Comme ça aucune ligne disparé et la médiane n'est plus faussé 👍
