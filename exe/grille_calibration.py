# -*- coding: utf-8 -*-
"""
Génère un PDF du cerfa avec une grille de calibration superposée.
Chaque ligne/colonne est tracée tous les 5 mm, avec étiquettes tous les 10 mm.
Origine : haut-gauche du document A4.
"""

import os
import io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

PDF_MODELE = os.path.join(os.path.dirname(__file__), "..", "cerfas", "cerfa_11389_05.pdf")
PDF_SORTIE = os.path.join(os.path.dirname(__file__), "grille_calibration.pdf")

PW = 595.28   # largeur A4 en pts
PH = 841.89   # hauteur A4 en pts
PT = 2.8346   # pts par mm

def y_rl(y_mm):
    """Convertit Y depuis haut-gauche (mm) vers ReportLab (pts, bas-gauche)."""
    return PH - y_mm * PT

def grille():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(PW, PH))

    # --- Lignes horizontales (Y) ---
    for y_mm in range(0, 298, 5):
        y = y_rl(y_mm)
        if y_mm % 10 == 0:
            c.setStrokeColorRGB(0.8, 0, 0)
            c.setLineWidth(0.4)
        else:
            c.setStrokeColorRGB(0.75, 0.75, 1.0)
            c.setLineWidth(0.2)
        c.line(0, y, PW, y)
        if y_mm % 10 == 0 and y_mm > 0:
            c.setFillColorRGB(0.8, 0, 0)
            c.setFont("Helvetica", 5)
            c.drawString(1, y + 1, f"{y_mm}")
            c.drawString(PW - 14, y + 1, f"{y_mm}")

    # --- Lignes verticales (X) ---
    for x_mm in range(0, 211, 5):
        x = x_mm * PT
        if x_mm % 10 == 0:
            c.setStrokeColorRGB(0, 0.6, 0)
            c.setLineWidth(0.4)
        else:
            c.setStrokeColorRGB(0.75, 1.0, 0.75)
            c.setLineWidth(0.2)
        c.line(x, 0, x, PH)
        if x_mm % 10 == 0 and x_mm > 0:
            c.setFillColorRGB(0, 0.5, 0)
            c.setFont("Helvetica", 5)
            c.drawString(x + 1, PH - 8, f"{x_mm}")
            c.drawString(x + 1, 2, f"{x_mm}")

    c.save()
    buf.seek(0)
    return buf

def main():
    if not os.path.exists(PDF_MODELE):
        print(f"ERREUR : modèle introuvable : {PDF_MODELE}")
        return

    reader = PdfReader(PDF_MODELE)
    page  = reader.pages[0]

    grille_buf = grille()
    grille_reader = PdfReader(grille_buf)
    grille_page   = grille_reader.pages[0]

    page.merge_page(grille_page)

    writer = PdfWriter()
    writer.add_page(page)
    with open(PDF_SORTIE, "wb") as f:
        writer.write(f)

    print(f"Grille générée : {PDF_SORTIE}")

if __name__ == "__main__":
    main()
