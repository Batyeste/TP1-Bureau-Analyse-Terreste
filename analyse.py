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
