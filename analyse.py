import urllib.request
import csv
from datetime import datetime

url = "https://raw.githubusercontent.com/planetsig/ufo-reports/master/csv-data/ufo-complete-geocoded-time-standardized.csv"
file_path = "releves_klaxo3.csv"

try:
    urllib.request.urlretrieve(url, file_path)
except Exception as e:
    print(f"erreur ({e})")

# --- var PHASE 1 ---
tot_lignes = 0
loaded_lignes = 0
cote_lignes = 0
invalid_lignes = []

# --- var PHASE 2 ---
donnees_propres = []
errors = {
    'datetime': {},
    'duration_seconds': {},
    'date_posted': {},
    'latitude': {},
    'longitude': {}
}

print("Analyse : ")

with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
    reader = csv.reader(f)
    for i, row in enumerate(reader):
        tot_lignes += 1
        
        # --- PHASE 1 ---
        if len(row) == 11:
            loaded_lignes += 1
            
            # --- PHASE 2 : Typage ---
            dt_val = row[0].strip()
            dur_val = row[5].strip()
            dp_val = row[8].strip()
            lat_val = row[9].strip()
            lon_val = row[10].strip()
            
            # datetime
            dt_clean = None
            try:
                dt_clean = datetime.strptime(dt_val, "%m/%d/%Y %H:%M")
            except Exception:
                errors['datetime'][dt_val] = errors['datetime'].get(dt_val, 0) + 1
                
            # duration_seconds
            dur_clean = None
            try:
                dur_clean = float(dur_val)
            except Exception:
                errors['duration_seconds'][dur_val] = errors['duration_seconds'].get(dur_val, 0) + 1
                
            # date_posted
            dp_clean = None
            try:
                dp_clean = datetime.strptime(dp_val, "%m/%d/%Y")
            except Exception:
                errors['date_posted'][dp_val] = errors['date_posted'].get(dp_val, 0) + 1
                
            # latitude
            lat_clean = None
            try:
                lat_clean = float(lat_val)
            except Exception:
                errors['latitude'][lat_val] = errors['latitude'].get(lat_val, 0) + 1
                
            # longitude
            lon_clean = None
            try:
                lon_clean = float(lon_val)
            except Exception:
                errors['longitude'][lon_val] = errors['longitude'].get(lon_val, 0) + 1

            # Conservation de la ligne 
            parsed_row = row.copy()
            parsed_row[0] = dt_clean
            parsed_row[5] = dur_clean
            parsed_row[8] = dp_clean
            parsed_row[9] = lat_clean
            parsed_row[10] = lon_clean
            donnees_propres.append(parsed_row)
            
        else:
            cote_lignes += 1
            if len(invalid_lignes) < 5:
                invalid_lignes.append((i, row))

print("\n" + "="*30)
print("Résultats phase 1")
print("="*30)
print(f"Total: {tot_lignes}, Chargées: {loaded_lignes}, Mis de côté: {cote_lignes}")
if invalid_lignes:
    print("Exemple ligne mal formatée:", invalid_lignes[0])

print("\n" + "="*30)
print("Résultat phase 2")
print("="*30)

# anomalie phase 2 calcul sum
count_2400 = sum(v for k, v in errors['datetime'].items() if '24:00' in k)
count_backtick = sum(v for k, v in errors['duration_seconds'].items() if '`' in k)
count_q_lat = sum(v for k, v in errors['latitude'].items() if 'q' in k.lower())

print(f"1. '24:00' (datetime) : {count_2400} erreurs -> Source: Témoin (qui saisit minuit comme 24h)")
print(f"2. Backtick '`' (duration_seconds) : {count_backtick} erreurs -> Source: Service de transmission (bug technique d'échappement)")
print(f"3. Lettre 'q' (latitude) : {count_q_lat} erreurs -> Source: Service de transmission (bug d'OCR ou géocodage)")

print("\n" + "="*30)
print("Résultat phase 3 : tri des canulars")
print("="*30)

# recherche de mots-clés de canular dans les témoignages
mots_canulars = ['hoax', 'fake', 'joke', 'prank', 'reflection', 'lol', 'parody', 'satire', 'spoof', 'troll', 'unbelievable', 'ridiculous', 'nonsense', 'fictitious', 'fabricated', 'false report']
nb_canulars = 0
total_valides = len(donnees_propres)

# L'index 7 = colonne "comments"
for row in donnees_propres:
    comment = row[7].lower() 
    if any(mot in comment for mot in mots_canulars):
        nb_canulars += 1

proportion = (nb_canulars / total_valides) * 100 if total_valides > 0 else 0


print(f"Nombre de canulars détectés : {nb_canulars}")
print(f"Proportion sur les lignes valides : {proportion:.2f}%")


print("\n" + "="*30)
print("Résultats phase 4 : Le premier verdict")
print("="*30)

try:
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import precision_score, recall_score
    import numpy as np

    X = []
    y = []

    for row in donnees_propres:
        # crée dans ^hase 3
        comment = str(row[7]).lower()
        is_hoax = 1 if any(mot in comment for mot in mots_canulars) else 0
        
        # remplace les 'none' par 0
        dur = float(row[5]) if row[5] is not None else 0.0
        lat = float(row[9]) if row[9] is not None else 0.0
        lon = float(row[10]) if row[10] is not None else 0.0
        
        X.append([dur, lat, lon])
        y.append(is_hoax)

    # split Train / Test 
    # garde 20% des données  piur modèles honnêtes
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # entrainement
    modele = RandomForestClassifier(class_weight='balanced', max_depth=5, random_state=42)
    modele.fit(X_train, y_train)

    # prédiction et évaluations
    y_pred = modele.predict(X_test)

    # calcul sur 100
    rappel = recall_score(y_test, y_pred, zero_division=0) * 100
    precision = precision_score(y_test, y_pred, zero_division=0) * 100

    print(f"Sur 100 canulars réellement présents, le système en attrape : {int(rappel)}")
    print(f"Sur 100 relevés que le système signale, ceux qui en sont vraiment : {int(precision)}")

except ImportError:
    print("problème, pip install scikit-learn")

print("\n" + "="*30)
print("Résultats phase 6 : Le modèle le plus bête")
print("="*30)

from sklearn.metrics import accuracy_score

# Le système du stagiaire : il prédit toujours 0 
y_pred_stagiaire = [0] * len(y_test)

# Taux de bonnes réponses 
accuracy_stagiaire = accuracy_score(y_test, y_pred_stagiaire) * 100
accuracy_modele = accuracy_score(y_test, y_pred) * 100

print(f"Taux de bonnes réponses du stagiaire : {accuracy_stagiaire:.2f}%")
print(f"Taux de bonnes réponses de notre vrai modèle : {accuracy_modele:.2f}%")
print(f"Rappel (canulars attrapés) du stagiaire : 0 (il n'en cherche aucun)")


print("\n" + "="*30)
print("Résultats phase 7 : Plusieurs témoins")
print("="*30)

from sklearn.model_selection import  GroupShuffleSplit

# doublons exacts
doublons = 0
donnees_uniques = []
lignes_vues = set()

for row in donnees_propres:
    ligne_str = str(row)
    if ligne_str in lignes_vues:
        doublons += 1
    else:
        lignes_vues.add(ligne_str)
        donnees_uniques.append(row)

print(f"Témoignages recopiés à l'identique (doublons) : {doublons}")

# Création des groupes 
# Règle : Même Date/Heure (datetime) + Même Ville (city) + Même État (state)
groupes = {}
X_uniques = []
y_uniques = []
group_ids = []

for i, row in enumerate(donnees_uniques):
    dt = row[0]
    city = str(row[1]).lower().strip()
    state = str(row[2]).lower().strip()
    
    cle_groupe = (dt, city, state)
    
    if cle_groupe not in groupes:
        groupes[cle_groupe] = len(groupes)
        
    group_ids.append(groupes[cle_groupe])
    
    comment = str(row[7]).lower()
    is_hoax = 1 if any(mot in comment for mot in mots_canulars) else 0
    
    dur = float(row[5]) if row[5] is not None else 0.0
    lat = float(row[9]) if row[9] is not None else 0.0
    lon = float(row[10]) if row[10] is not None else 0.0
    
    X_uniques.append([dur, lat, lon])
    y_uniques.append(is_hoax)

# métriques demandées
group_counts = np.bincount(group_ids)
nb_evenements_multiples = np.sum(group_counts > 1)
max_temoins = np.max(group_counts)

print(f"Événements avec >1 témoin : {nb_evenements_multiples}")
print(f"Maximum de témoins pour un seul événement : {max_temoins}")

# problème de l'ancienne découpe
X_train_old, X_test_old, y_train_old, y_test_old, id_train_old, id_test_old = train_test_split(
    X_uniques, y_uniques, group_ids, test_size=0.2, random_state=42
)

train_groups_set = set(id_train_old)
test_groups_set = set(id_test_old)
groupes_a_cheval = train_groups_set.intersection(test_groups_set)

lignes_a_cheval = sum(group_counts[g] for g in groupes_a_cheval)
print(f"Relevés à cheval sur les deux côtés (Ancienne découpe) : {lignes_a_cheval}")

# Nouvelle découpe par événement
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train_idx, test_idx = next(gss.split(X_uniques, y_uniques, groups=group_ids))

X_train_new = [X_uniques[i] for i in train_idx]
y_train_new = [y_uniques[i] for i in train_idx]
X_test_new = [X_uniques[i] for i in test_idx]
y_test_new = [y_uniques[i] for i in test_idx]

# Entraînement / Comparaison (tets du Conseil)
modele = RandomForestClassifier(class_weight='balanced', max_depth=5, random_state=42)

modele.fit(X_train_old, y_train_old)
y_pred_old = modele.predict(X_test_old)
rappel_old = recall_score(y_test_old, y_pred_old, zero_division=0) * 100
precision_old = precision_score(y_test_old, y_pred_old, zero_division=0) * 100

modele.fit(X_train_new, y_train_new)
y_pred_new = modele.predict(X_test_new)
rappel_new = recall_score(y_test_new, y_pred_new, zero_division=0) * 100
precision_new = precision_score(y_test_new, y_pred_new, zero_division=0) * 100

print(f"\nScores Phase 4 Avant (Découpe naïve)   -> Rappel : {int(rappel_old)} | Précision : {int(precision_old)}")
print(f"Scores Phase 4 Après (Découpe stricte) -> Rappel : {int(rappel_new)} | Précision : {int(precision_new)}")

id_cible = np.argmax(group_counts)
test_group_set = set([group_ids[i] for i in test_idx])
print(f"Tous les {max_temoins} témoins de cet événement ont été placés dans :", "Test" if id_cible in test_group_set else "Apprentissage")
cpt = 0
for i, gid in enumerate(group_ids):
    if gid == id_cible:
        print(f" - Date: {donnees_uniques[i][0]} | Ville: {donnees_uniques[i][1]} | État: {donnees_uniques[i][2]} | Durée: {donnees_uniques[i][5]}")
        cpt += 1
        if cpt >= 4:
            print("   ... (suite des témoins masquée pour l'affichage)")
            break


print("\n" + "="*30)
print("Résultats phase 8 : L'ordre des choses")
print("="*30)


# utiliser 'date_posted' (index 8).
donnees_chronologiques = sorted(
    donnees_uniques, 
    key=lambda x: x[8] if x[8] is not None else datetime.min
)

# Découpe temporelle (80% passé pour apprendre, 20% futur pour tester)
split_index = int(len(donnees_chronologiques) * 0.8)
train_time = donnees_chronologiques[:split_index]
test_time = donnees_chronologiques[split_index:]

# exactrc
date_coupure = test_time[0][8]
date_coupure_str = date_coupure.strftime("%d/%m/%Y") if date_coupure else "Inconnue"

# extract des X et y pour les deux sets
def extract_features(data_subset):
    X_sub, y_sub = [], []
    for row in data_subset:
        comment = str(row[7]).lower()
        is_hoax = 1 if any(mot in comment for mot in mots_canulars) else 0
        dur = float(row[5]) if row[5] is not None else 0.0
        lat = float(row[9]) if row[9] is not None else 0.0
        lon = float(row[10]) if row[10] is not None else 0.0
        X_sub.append([dur, lat, lon])
        y_sub.append(is_hoax)
    return X_sub, y_sub

X_train_t, y_train_t = extract_features(train_time)
X_test_t, y_test_t = extract_features(test_time)

# calcul stats
nb_train = len(train_time)
nb_test = len(test_time)
prop_train = (sum(y_train_t) / nb_train) * 100 if nb_train > 0 else 0
prop_test = (sum(y_test_t) / nb_test) * 100 if nb_test > 0 else 0

# entrainement modele
modele.fit(X_train_t, y_train_t)
y_pred_t = modele.predict(X_test_t)

rappel_t = recall_score(y_test_t, y_pred_t, zero_division=0) * 100
precision_t = precision_score(y_test_t, y_pred_t, zero_division=0) * 100

print(f"La date de coupure : {date_coupure_str}")
print(f"Relevés pour apprendre (Passé) : {nb_train} | Relevés pour tester (Futur) : {nb_test}")
print(f"Proportion de canulars : Apprentissage = {prop_train:.2f}% | Test = {prop_test:.2f}%")
print(f"Scores Phase 4 temporelle -> Rappel : {int(rappel_t)} | Précision : {int(precision_t)}")


print("\n" + "="*30)
print("Résultats phase 9 : Les cases vides")
print("="*30)

noms_colonnes = ['datetime', 'city', 'state', 'country', 'shape', 'duration_seconds', 'duration_hours_min', 'comments', 'date_posted', 'latitude', 'longitude']

# detrerminer si une case est vide
def est_vide(val):
    if val is None:
        return True
    if isinstance(val, str) and val.strip() == '':
        return True
    return False

# Compter les vides par colonne
compte_vides = {col: 0 for col in noms_colonnes}
for row in donnees_uniques:
    for i, val in enumerate(row):
        if est_vide(val):
            compte_vides[noms_colonnes[i]] += 1

# Trouver les 3 colonnes avec le plus de trous
top3_vides = sorted(compte_vides.items(), key=lambda x: x[1], reverse=True)[:3]
print(f"Les 3 colonnes les plus trouées sont : {top3_vides}\n")

# proportions pour ces 3 colonnes
colonnes_a_analyser = [col for col, count in top3_vides]

for col_name in colonnes_a_analyser:
    col_idx = noms_colonnes.index(col_name)
    
    hoax_vide = total_vide = 0
    hoax_rempli = total_rempli = 0

    #  pour chaque ligne, vérif si colonne vide ou remplie
    for row in donnees_uniques:
        comment = str(row[7]).lower()
        is_hoax = 1 if any(mot in comment for mot in mots_canulars) else 0
        
        if est_vide(row[col_idx]):
            total_vide += 1
            if is_hoax: hoax_vide += 1
        else:
            total_rempli += 1
            if is_hoax: hoax_rempli += 1
            
    prop_vide = (hoax_vide / total_vide * 100) if total_vide > 0 else 0
    prop_rempli = (hoax_rempli / total_rempli * 100) if total_rempli > 0 else 0
    
    print(f"Colonne '{col_name}':")
    print(f"  - Si VIDE   : {prop_vide:.2f}% de canulars ({hoax_vide}/{total_vide})")
    print(f"  - Si REMPLI : {prop_rempli:.2f}% de canulars ({hoax_rempli}/{total_rempli})\n")

print("\n" + "="*30)
print("Résultats phase 10 : La chaine de traitement")
print("="*30)

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

# Extraction brute (Sans AUCUN calcul ni remplacement)
X_raw = []
y_raw = []

for row in donnees_uniques:
    comment = str(row[7]).lower()
    is_hoax = 1 if any(mot in comment for mot in mots_canulars) else 0
    y_raw.append(is_hoax)
    
    dur = float(row[5]) if row[5] is not None else np.nan
    lat = float(row[9]) if row[9] is not None else np.nan
    lon = float(row[10]) if row[10] is not None else np.nan
    
    X_raw.append([dur, lat, lon])

# découpe malchanceuse
X_train_p, X_test_p, y_train_p, y_test_p = train_test_split(
    X_raw, y_raw, test_size=0.2, stratify=y_raw, random_state=42
)

prop_train_p = (sum(y_train_p) / len(y_train_p)) * 100
prop_test_p = (sum(y_test_p) / len(y_test_p)) * 100

# chaîne de traitement complète
pipeline = Pipeline([
    ('imputer', SimpleImputer(strategy='median', add_indicator=True)),
    ('classifier', RandomForestClassifier(class_weight='balanced', max_depth=5, random_state=42))
])

pipeline.fit(X_train_p, y_train_p)

# Éval final
y_pred_p = pipeline.predict(X_test_p)
rappel_p = recall_score(y_test_p, y_pred_p, zero_division=0) * 100
precision_p = precision_score(y_test_p, y_pred_p, zero_division=0) * 100

print(f"Proportions - Apprentissage : {prop_train_p:.2f}% | Test : {prop_test_p:.2f}%")
print(f"Scores Phase 10 -> Rappel : {int(rappel_p)} | Précision : {int(precision_p)}")

# Un témoin signale un OVNI à Paris, mais "oublie" de préciser la durée (trou = np.nan)
releve_invente = [[np.nan, 48.8566, 2.3522]] 

prediction = pipeline.predict(releve_invente)
texte_pred = "CANULAR" if prediction[0] == 1 else "NON CANULAR"

print(f"Relevé reçu brut : {releve_invente[0]}")
print(f"Prédiction immédiate : {texte_pred}")

print("\n" + "="*30)
print("Résultats phase 11 : Combien de temps ça a duré")
print("="*30)

import re

# parseur pour lire le texte du témoin
def extraire_duree(texte):
    texte = str(texte).lower()
    match = re.search(r'([\d\.,]+)', texte)
    if not match: return None
    try:
        val = float(match.group(1).replace(',', '.'))
    except:
        return None
    
    # conversion en secondes
    if 'sec' in texte or 's' in texte.split(): return val
    if 'min' in texte or 'm' in texte.split(): return val * 60
    if 'hour' in texte or 'hr' in texte or 'h' in texte.split(): return val * 3600
    if 'day' in texte or 'd' in texte.split(): return val * 86400
    if 'week' in texte: return val * 86400 * 7
    if 'month' in texte: return val * 86400 * 30
    if 'year' in texte: return val * 86400 * 365
    return None

inutilisables = 0
contradictions = 0
plus_un_jour = 0
valeurs_valides_pour_mediane = []
exemples_contradiction = []
toutes_les_durees = [] 

# parcourt des données de la phase 7
for row in donnees_uniques:
    dur_sec = row[5]
    texte_brut = row[6] 
    
    dur_extraite = extraire_duree(texte_brut)
    
    # détectction des contradictions
    est_contradiction = False
    if dur_sec == 0 and dur_extraite is not None and dur_extraite > 0:
        est_contradiction = True
        contradictions += 1
        if len(exemples_contradiction) < 1:
            exemples_contradiction.append((dur_sec, texte_brut, dur_extraite))
            
    # fusion ou non
    duree_finale = dur_extraite if est_contradiction else dur_sec
    if duree_finale is None:
        duree_finale = dur_extraite
        
    # traitage des aberrations
    if duree_finale is None or duree_finale <= 0:
        inutilisables += 1
        toutes_les_durees.append((None, texte_brut))
    else:
        toutes_les_durees.append((duree_finale, texte_brut))
        
        if duree_finale > 86400:
            plus_un_jour += 1
            
        if duree_finale <= 604800:
            valeurs_valides_pour_mediane.append(duree_finale)
        else:
            inutilisables += 1

# finaux
mediane = np.median(valeurs_valides_pour_mediane) if valeurs_valides_pour_mediane else 0
top_3 = sorted([d for d in toutes_les_durees if d[0] is not None], key=lambda x: x[0], reverse=True)[:3]

print(f"Relevés dont la durée reste inutilisable : {inutilisables}")
print(f"Contradictions réparées (0 vs texte) : {contradictions}")
print(f"Durée médiane corrigée : {mediane} secondes")
print(f"Relevés annonçant > 1 jour : {plus_un_jour}")
print("\n--- Les 3 durées les plus longues (Aberrations) ---")
for i, (val, txt) in enumerate(top_3):
    print(f"{i+1}. {val} sec -> Texte écrit : '{txt}'")
    
if exemples_contradiction:
    print(f"La machine disait : {exemples_contradiction[0][0]} sec")
    print(f"Le témoin a écrit : '{exemples_contradiction[0][1]}'")
    print(f"Nous avons corrigé à : {exemples_contradiction[0][2]} sec")