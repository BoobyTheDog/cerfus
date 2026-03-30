# Projet : Générateur PDF Cerfa 11389\*05 (S3115h) — Pharmacien/Fournisseur

## Contexte

Je développe une application WinDev 27 de gestion de facturation pour pharmaciens.
J'ai besoin d'un outil Python qui prend en entrée un dictionnaire de champs (JSON)
et génère un PDF du Cerfa 11389\*05 (feuille de soins pharmacien, référence S3115h)
correctement rempli, en superposant le texte sur l'image du formulaire vierge.

Le Cerfa est un formulaire A4 (210 × 297 mm). Le fichier modèle est une image JPEG
encapsulée dans un PDF (pas un formulaire PDF avec champs AcroForm).

---

## Ce que tu dois produire

### 1. `cerfa_pharmacien.py` — module principal

Un module Python avec une fonction unique exposée :

```python
def remplir_cerfa(champs_json: str, chemin_sortie: str) -> int:
    """
    Superpose les champs texte sur le Cerfa modèle et génère un PDF rempli.
    Retourne 0 si succès, 1 JSON invalide, 2 modèle introuvable, 3 autre erreur.
    """
```

**Dépendances Python :** `pypdf`, `reportlab`

**Principe technique :**

- Lire le PDF modèle avec `pypdf.PdfReader`
- Créer une couche texte transparente avec `reportlab.pdfgen.canvas` sur page A4
- Fusionner la couche sur le modèle avec `page.merge_page()`
- Écrire le résultat avec `pypdf.PdfWriter`

**Conversions de coordonnées :**

- Page A4 = 210 × 297 mm = 595.28 × 841.89 pts (1mm = 2.8346 pts)
- ReportLab : origine en BAS-GAUCHE → `y_pts = hauteur_page - (y_mm × 2.8346)`
- Toutes les coordonnées dans le code sont en mm (origine HAUT-GAUCHE), converties à l'appel

**Police :** Helvetica 7pt pour tous les champs

---

### 2. Champs à remplir et leurs coordonnées (en mm, origine haut-gauche)

> **Convention cases par case** : `x_centre = X_début + i × espacement + espacement/2`
> utiliser `drawCentredString` pour centrer le caractère dans sa case.

#### En-tête

| Clé JSON       | X_début | Y    | Espacement | Format    | Remarque          |
| -------------- | ------- | ---- | ---------- | --------- | ----------------- |
| `num_facture`  | 152     | 19   | 5 mm/case  | texte     | max 9 caractères  |
| `date_facture` | 157     | 24   | 5 mm/case  | JJMMAAAA  | 8 cases           |

#### Bénéficiaire des soins

| Clé JSON         | X_début | Y  | Espacement | Format   | Remarque                    |
| ---------------- | ------- | -- | ---------- | -------- | --------------------------- |
| `nir`            | 58      | 45 | 5 mm/case  | texte    | 13 chiffres                 |
| `cle_nir`        | 123     | 45 | 5 mm/case  | texte    | 2 chiffres (58 + 13×5 = 123)|
| `code_organisme` | 152     | 45 | 5 mm/case  | texte    | 9 caractères                |
| `date_naissance` | 58      | 52 | 5 mm/case  | JJMMAAAA | 8 cases                     |

> Champs ignorés : `nom_benef`, `nom_assure`, `nir_assure`, `cle_nir_assure`, `adresse_assure`

#### Pharmacien / Fournisseur

| Clé JSON            | X   | Y   | X max | Align | Remarque        |
| ------------------- | --- | --- | ----- | ----- | --------------- |
| `nom_pharmacien`    | 20  | 90  | 100   | G     | texte libre     |
| `identifiant_pharm` | 20  | 100 | 100   | G     | texte libre     |
| `raison_sociale`    | 110 | 90  | 200   | G     | texte libre     |
| `num_structure`     | 110 | 100 | 200   | G     | texte libre     |

#### Prescripteur

| Clé JSON             | X_début | Y   | Espacement | Format | Remarque              |
| -------------------- | ------- | --- | ---------- | ------ | --------------------- |
| `identifiant_prescr` | 58      | 130 | 5 mm/case  | texte  | max 9 caractères      |

> Champs ignorés : `nom_prescripteur`, `raison_sociale_prescr`, `num_structure_prescr`

#### Conditions de prise en charge

| Clé JSON            | X_début | Y   | Espacement | Format   | Remarque |
| ------------------- | ------- | --- | ---------- | -------- | -------- |
| `date_prescription` | 58      | 140 | 5 mm/case  | JJMMAAAA | 8 cases  |
| `date_accord_prea`  | 158     | 140 | 5 mm/case  | JJMMAAAA | 8 cases  |
| `num_atmp`          | 70      | 169 | 5 mm/case  | texte    | max 10 caractères |
| `date_atmp`         | 157     | 169 | 5 mm/case  | JJMMAAAA | 8 cases  |

> Champ ignoré : `accident_tiers` / `date_accident`

#### Cases à cocher — afficher "X" centré si condition vraie

| Clé JSON           | Valeur déclenchante | X   | Y   |
| ------------------ | ------------------- | --- | --- |
| `nature_assurance` | "MALADIE"           | 17  | 145 |
| `nature_assurance` | "ALD"               | 62  | 152 |
| `nature_assurance` | "PREVENTION"        | 103 | 152 |
| `nature_assurance` | "AUTRE"             | 125 | 152 |
| `nature_assurance` | "ATMP"              | 17  | 169 |
| `dispense_oblig`   | "O"                 | 90  | 255 |
| `dispense_compl`   | "O"                 | 186 | 255 |
| `impossible_signer`| "O"                 | 186 | 267 |

#### Produits et prestations LPP (10 lignes max)

- Y ligne 1 = 182 mm, espacement entre lignes = 4 mm
- Clés suffixées `_01` à `_10`

| Colonne       | Clé base     | X départ | X max | Align  |
| ------------- | ------------ | -------- | ----- | ------ |
| Code          | `lpp_code`   | 15       | 30    | G      |
| Codage LPP    | `lpp_codage` | 32       | 57    | G      |
| Prix de vente | `lpp_prix`   | —        | 86    | D (drawRightString) |
| Base SS       | `lpp_base`   | —        | 113   | D (drawRightString) |

#### Montant total

| Clé JSON        | X_début | Y   | Espacement | Format | Remarque                              |
| --------------- | ------- | --- | ---------- | ------ | ------------------------------------- |
| `montant_total` | 108     | 246 | 5 mm/case  | NNNNNN | 6 cases (4 entiers + 2 décimaux, virgule déjà imprimée sur le cerfa) |

---

### 3. `build_exe.bat` — compilation en exécutable Windows autonome

```bat
@echo off
pip install pyinstaller pypdf reportlab
pyinstaller --onefile --name cerfa_pharmacien cerfa_pharmacien.py
echo Executable : dist\cerfa_pharmacien.exe
```

---

### 4. `cerfa_pharmacien_cli.py` — wrapper CLI pour appel depuis WinDev

Wrapper qui lit les arguments `sys.argv` et appelle `remplir_cerfa()` :

```
Usage : cerfa_pharmacien_cli.py <champs.json> <sortie.pdf>
   ou  : cerfa_pharmacien_cli.py --json '{"num_facture":"..."}' <sortie.pdf>
Retour : exit code 0=succès, 1/2/3=erreur
```

Appel depuis WinDev via `LanceAppliEx()` :

```wl
// WLangage
sJSON      est une chaîne = "chemin\vers\champs.json"
sSortie    est une chaîne = "C:\output\cerfa_001.pdf"
nRetour    est un entier

nRetour = LanceAppliEx("cerfa_pharmacien.exe " + sJSON + " " + sSortie,
                        exeAttendreFin)
SI nRetour <> 0 ALORS
    Erreur("Génération Cerfa échouée — code " + nRetour)
FIN
```

---

### 5. `test_cerfa.py` — jeu de tests

Un script de test avec un exemple complet couvrant :

- Cas nominal (tous les champs remplis, 2 lignes LPP, nature MALADIE)
- Cas AT/MP (nature ATMP, numéro AT/MP renseigné)
- Cas minimal (seulement les champs obligatoires)

Chaque test génère un PDF nommé `test_<cas>.pdf` et vérifie que le fichier est créé et non vide.

---

## Structure de fichiers attendue

```
exe/
├── cerfa_pharmacien.py       ← module principal (à créer)
├── cerfa_pharmacien_cli.py   ← wrapper CLI (à créer)
├── test_cerfa.py             ← tests (à créer)
├── build_exe.bat             ← script compilation (à créer)
└── cerfa_errors.log          ← généré automatiquement à l'exécution

cerfas/
└── cerfa_11389_05.pdf        ← modèle Cerfa (ne pas modifier)
```

---

## Contraintes techniques importantes

1. **Coordonnées** : toutes définies en mm dans une constante `CHAMPS` (dict ou liste de tuples),
   converties en pts ReportLab uniquement à l'écriture. Jamais de pts en dur dans le code.

2. **Cases par case** : les chiffres/caractères sont centrés individuellement dans leur case.
   Utiliser `drawCentredString` avec `x_centre = X_début + i×espacement + espacement/2`.

3. **Y inversé ReportLab** : toujours appliquer `y_pts = PH - (y_mm * PT)`
   où `PH = 841.89` et `PT = 2.8346`.

4. **Fusion PDF** : utiliser `pypdf` `page.merge_page()`.

5. **Gestion d'erreurs** : toute exception est loguée dans `cerfa_errors.log`
   avec horodatage, la fonction retourne un code entier (jamais d'exception propagée).

6. **Encodage** : tout le code en UTF-8, les chaînes JSON acceptent les caractères accentués.

7. **Le modèle PDF** est cherché dans `../cerfas/cerfa_11389_05.pdf` relativement au script.

---

## Exemple d'appel complet

```python
import json
from cerfa_pharmacien import remplir_cerfa

champs = {
    "num_facture":        "806539078",
    "date_facture":       "31122025",
    "nir":                "1850375108042",
    "cle_nir":            "17",
    "date_naissance":     "15031985",
    "code_organisme":     "013490000",
    "nom_pharmacien":     "DUPONT Marie",
    "identifiant_pharm":  "10012345678",
    "raison_sociale":     "Pharmacie du Centre",
    "num_structure":      "750123456",
    "identifiant_prescr": "800123456",
    "date_prescription":  "10032025",
    "date_accord_prea":   "",
    "nature_assurance":   "MALADIE",
    "num_atmp":           "",
    "date_atmp":          "",
    "lpp_code_01":        "VER",
    "lpp_codage_01":      "2280660",
    "lpp_prix_01":        "50,00",
    "lpp_base_01":        "4,12",
    "lpp_code_02":        "MAT",
    "lpp_codage_02":      "1137722",
    "lpp_prix_02":        "23,50",
    "lpp_base_02":        "2,10",
    "montant_total":      "007310",
    "dispense_oblig":     "N",
    "dispense_compl":     "N",
    "impossible_signer":  "N",
}

code = remplir_cerfa(json.dumps(champs, ensure_ascii=False), "cerfa_rempli.pdf")
print("OK" if code == 0 else f"Erreur {code}")
```
