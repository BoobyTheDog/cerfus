# -*- coding: utf-8 -*-
"""
Générateur PDF Cerfa 11389*05 (S3115h) — Pharmacien/Fournisseur
"""

import os
import io
import json
import logging
from datetime import datetime

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------
PW = 595.28   # largeur A4 en pts
PH = 841.89   # hauteur A4 en pts
PT = 2.8346   # pts par mm

PDF_MODELE = os.path.join(os.path.dirname(__file__), "..", "cerfas", "cerfa_11389_05.pdf")
LOG_FILE   = os.path.join(os.path.dirname(__file__), "cerfa_errors.log")

# ---------------------------------------------------------------------------
# Helpers coordonnées
# ---------------------------------------------------------------------------
def _y(y_mm):
    return PH - y_mm * PT

def _x(x_mm):
    return x_mm * PT

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
def _init_log():
    logging.basicConfig(
        filename=LOG_FILE,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        level=logging.ERROR,
    )

# ---------------------------------------------------------------------------
# Rendu des champs
# ---------------------------------------------------------------------------
def _cases(c, texte, x_debut, y_mm, espacement=5.0, max_chars=None):
    """Affiche chaque caractère centré dans sa case (drawCentredString)."""
    if max_chars:
        texte = texte[:max_chars]
    for i, ch in enumerate(texte):
        xc = _x(x_debut + i * espacement + espacement / 2)
        c.drawCentredString(xc, _y(y_mm), ch)


def _texte(c, texte, x_mm, y_mm):
    """Affiche un texte aligné à gauche."""
    c.drawString(_x(x_mm), _y(y_mm), texte)


def _droite(c, texte, x_max_mm, y_mm):
    """Affiche un texte aligné à droite, bord droit à x_max_mm."""
    c.drawRightString(_x(x_max_mm), _y(y_mm), texte)


def _case_cocher(c, x_mm, y_mm):
    """Affiche un X centré dans une case à cocher."""
    c.drawCentredString(_x(x_mm), _y(y_mm), "X")


# ---------------------------------------------------------------------------
# Construction de la couche texte
# ---------------------------------------------------------------------------
def _creer_couche(champs: dict) -> io.BytesIO:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(PW, PH))
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0, 0, 0)

    g = champs.get  # raccourci

    # --- En-tête ---
    _cases(c, g("num_facture",  ""), 152, 19, max_chars=9)
    _cases(c, g("date_facture", ""), 157, 24)          # format JJMMAAAA

    # --- Bénéficiaire ---
    _cases(c, g("nir",              ""), 58,  45)      # 13 chiffres
    _cases(c, g("cle_nir",          ""), 123, 45)      # 2 chiffres
    _cases(c, g("code_organisme",   ""), 152, 45, max_chars=9)
    _cases(c, g("date_naissance",   ""), 58,  52)      # format JJMMAAAA

    # --- Pharmacien / Fournisseur ---
    _texte(c, g("nom_pharmacien",    ""), 20,  90)
    _texte(c, g("identifiant_pharm", ""), 20,  100)
    _texte(c, g("raison_sociale",    ""), 110, 90)
    _texte(c, g("num_structure",     ""), 110, 100)

    # --- Prescripteur ---
    _cases(c, g("identifiant_prescr", ""), 58, 130, max_chars=9)

    # --- Conditions de prise en charge ---
    _cases(c, g("date_prescription", ""), 58,  140)    # format JJMMAAAA
    _cases(c, g("date_accord_prea",  ""), 158, 140)    # format JJMMAAAA
    _cases(c, g("num_atmp",          ""), 70,  169, max_chars=10)
    _cases(c, g("date_atmp",         ""), 157, 169)    # format JJMMAAAA

    # --- Cases à cocher : nature assurance ---
    nature = g("nature_assurance", "")
    cases_nature = {
        "MALADIE":    (17,  145),
        "ALD":        (62,  152),
        "PREVENTION": (103, 152),
        "AUTRE":      (125, 152),
        "ATMP":       (17,  169),
    }
    if nature in cases_nature:
        _case_cocher(c, *cases_nature[nature])

    # --- Cases à cocher : booléens ---
    if g("dispense_oblig",    "N") == "O":
        _case_cocher(c, 90,  255)
    if g("dispense_compl",    "N") == "O":
        _case_cocher(c, 186, 255)
    if g("impossible_signer", "N") == "O":
        _case_cocher(c, 186, 267)

    # --- Lignes LPP (10 max) ---
    for i in range(1, 11):
        sfx = f"_{i:02d}"
        code   = g(f"lpp_code{sfx}",   "")
        codage = g(f"lpp_codage{sfx}", "")
        prix   = g(f"lpp_prix{sfx}",   "")
        base   = g(f"lpp_base{sfx}",   "")
        if not any([code, codage, prix, base]):
            continue
        y = 182 + (i - 1) * 4
        _texte( c, code,   15,  y)
        _texte( c, codage, 32,  y)
        _droite(c, prix,   86,  y)
        _droite(c, base,   113, y)

    # --- Montant total ---
    _cases(c, g("montant_total", ""), 108, 246, max_chars=6)  # NNNNNN virgule déjà sur le cerfa

    c.save()
    buf.seek(0)
    return buf


# ---------------------------------------------------------------------------
# Fonction publique
# ---------------------------------------------------------------------------
def remplir_cerfa(champs_json: str, chemin_sortie: str) -> int:
    """
    Superpose les champs texte sur le Cerfa modèle et génère un PDF rempli.
    Retourne 0 si succès, 1 JSON invalide, 2 modèle introuvable, 3 autre erreur.
    """
    _init_log()

    # Validation JSON
    try:
        champs = json.loads(champs_json)
    except json.JSONDecodeError as e:
        logging.error("JSON invalide : %s", e)
        return 1

    # Vérification modèle
    if not os.path.exists(PDF_MODELE):
        logging.error("Modèle introuvable : %s", PDF_MODELE)
        return 2

    try:
        reader = PdfReader(PDF_MODELE)
        page   = reader.pages[0]

        couche_buf    = _creer_couche(champs)
        couche_reader = PdfReader(couche_buf)
        page.merge_page(couche_reader.pages[0])

        writer = PdfWriter()
        writer.add_page(page)
        with open(chemin_sortie, "wb") as f:
            writer.write(f)

        return 0

    except Exception as e:
        logging.error("Erreur génération : %s", e)
        return 3
