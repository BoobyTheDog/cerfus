# Générateur PDF Cerfa 11389*05 — Pharmacien/Fournisseur

Outil Python qui génère un PDF du Cerfa 11389\*05 (feuille de soins pharmacien S3115h)
en superposant les données texte sur le formulaire vierge.

---

## Prérequis

- **Python 3.10+**
- Bibliothèques : `pypdf`, `reportlab`

```bash
python -m pip install pypdf reportlab
```

- Le fichier modèle **`cerfas/cerfa_11389_05.pdf`** doit être présent (formulaire vierge, non modifié).

---

## Structure du projet

```
cerfus/
├── cerfas/
│   └── cerfa_11389_05.pdf        ← modèle Cerfa vierge (ne pas modifier)
├── exe/
│   ├── cerfa_fournisseur.py      ← module principal
│   ├── cerfa_fournisseur_cli.py  ← wrapper CLI (appel depuis WinDev ou terminal)
│   ├── build_exe.bat             ← compilation en .exe autonome
│   └── cerfa_errors.log          ← journal d'erreurs (généré automatiquement)
└── README.md
```

---

## Utilisation

### En Python

```python
import json
from cerfa_fournisseur import remplir_cerfa

champs = { ... }  # voir section Paramètres ci-dessous

code = remplir_cerfa(json.dumps(champs, ensure_ascii=False), "sortie.pdf")
# code retour : 0=succès  1=JSON invalide  2=modèle introuvable  3=autre erreur
```

### En ligne de commande

```bash
# Via fichier JSON
python cerfa_fournisseur_cli.py champs.json sortie.pdf

# Via JSON inline
python cerfa_fournisseur_cli.py --json "{\"num_facture\":\"12345\"}" sortie.pdf
```

### Depuis WinDev (WLangage)

```wl
sJSON   est une chaîne = "C:\chemin\vers\champs.json"
sSortie est une chaîne = "C:\output\cerfa_001.pdf"
nRetour est un entier

nRetour = LanceAppliEx("cerfa_fournisseur.exe " + sJSON + " " + sSortie, exeAttendreFin)
SI nRetour <> 0 ALORS
    Erreur("Génération Cerfa échouée — code " + nRetour)
FIN
```

---

## Paramètres JSON

Tous les champs sont des chaînes. Les champs non renseignés peuvent être omis ou passés à `""`.

### En-tête

| Clé              | Format       | Exemple        | Description                          |
|------------------|--------------|----------------|--------------------------------------|
| `num_facture`    | texte        | `"806539078"`  | Numéro de facture (max 9 caractères) |
| `date_facture`   | JJMMAAAA     | `"31122025"`   | Date de facturation                  |

### Bénéficiaire des soins

| Clé              | Format       | Exemple          | Description                        |
|------------------|--------------|------------------|------------------------------------|
| `nir`            | 13 chiffres  | `"1850375108042"`| Numéro de sécurité sociale         |
| `cle_nir`        | 2 chiffres   | `"17"`           | Clé NIR                            |
| `date_naissance` | JJMMAAAA     | `"15031985"`     | Date de naissance                  |
| `code_organisme` | 9 caractères | `"013490000"`    | Code organisme destinataire        |

### Pharmacien / Fournisseur

| Clé                 | Format    | Exemple                  | Description              |
|---------------------|-----------|--------------------------|--------------------------|
| `nom_pharmacien`    | texte     | `"DUPONT Marie"`         | Nom du pharmacien        |
| `identifiant_pharm` | texte     | `"10012345678"`          | Numéro FINESS            |
| `raison_sociale`    | texte     | `"Pharmacie du Centre"`  | Raison sociale           |
| `num_structure`     | texte     | `"750123456"`            | Numéro de structure      |

### Prescripteur

| Clé                  | Format       | Exemple       | Description                         |
|----------------------|--------------|---------------|-------------------------------------|
| `identifiant_prescr` | 9 caractères | `"800123456"` | Numéro RPPS/ADELI du prescripteur   |

### Conditions de prise en charge

| Clé                 | Format       | Exemple        | Description                          |
|---------------------|--------------|----------------|--------------------------------------|
| `date_prescription` | JJMMAAAA     | `"10032025"`   | Date de prescription                 |
| `date_accord_prea`  | JJMMAAAA     | `"15032025"`   | Date d'entente préalable             |
| `nature_assurance`  | voir liste   | `"MALADIE"`    | Nature de l'assurance (voir valeurs) |
| `num_atmp`          | texte        | `"2025/12345"` | Numéro AT/MP (max 10 caractères)     |
| `date_atmp`         | JJMMAAAA     | `"15062024"`   | Date de l'AT/MP                      |

**Valeurs acceptées pour `nature_assurance` :**

| Valeur       | Case cochée          |
|--------------|----------------------|
| `"MALADIE"`  | Maladie              |
| `"ALD"`      | ALD                  |
| `"PREVENTION"`| Prévention          |
| `"AUTRE"`    | Autre                |
| `"ATMP"`     | Accident du travail  |

### Cases à cocher (booléens)

Passer `"O"` pour cocher, `"N"` ou `""` pour laisser vide.

| Clé                | Description                        |
|--------------------|------------------------------------|
| `dispense_oblig`   | Dispense de l'assuré (AMO)         |
| `dispense_compl`   | Dispense complémentaire (AMC)      |
| `impossible_signer`| Impossibilité de signer du patient |

### Lignes LPP (10 lignes maximum)

Les clés sont suffixées `_01` à `_10`. Les lignes vides sont ignorées automatiquement.

| Clé              | Format | Exemple      | Description         |
|------------------|--------|--------------|---------------------|
| `lpp_code_XX`    | texte  | `"VER"`      | Code prestation     |
| `lpp_codage_XX`  | texte  | `"2280660"`  | Code LPP            |
| `lpp_prix_XX`    | texte  | `"50,00"`    | Prix de vente       |
| `lpp_base_XX`    | texte  | `"4,12"`     | Base de remboursement SS |

### Montant total

| Clé             | Format | Exemple    | Description                                                       |
|-----------------|--------|------------|-------------------------------------------------------------------|
| `montant_total` | NNNNNN | `"007310"` | 4 chiffres entiers + 2 décimaux, sans virgule (déjà sur le cerfa) |

---

## Exemple complet

```json
{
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
    "impossible_signer":  "N"
}
```

---

## Codes retour

| Code | Signification         |
|------|-----------------------|
| 0    | Succès                |
| 1    | JSON invalide         |
| 2    | Modèle PDF introuvable|
| 3    | Autre erreur          |

En cas d'erreur, le détail est écrit dans `exe/cerfa_errors.log`.
