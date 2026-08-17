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

