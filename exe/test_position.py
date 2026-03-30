# -*- coding: utf-8 -*-
"""Test de positionnement d'un champ sur le cerfa."""

import os
import io
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

PDF_MODELE = os.path.join(os.path.dirname(__file__), "..", "cerfas", "cerfa_11389_05.pdf")
PDF_SORTIE = os.path.join(os.path.dirname(__file__), "test_position.pdf")

PW = 595.28
PH = 841.89
PT = 2.8346

def y_rl(y_mm):
    return PH - y_mm * PT

def x_pt(x_mm):
    return x_mm * PT

def creer_couche_test():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(PW, PH))
    c.setFont("Helvetica", 7)
    c.setFillColorRGB(0, 0, 0)

    # num_facture : X_début=154, Y=19, 5mm/case
    num_facture = "806539078"
    for i, ch in enumerate(num_facture):
        x_centre = x_pt(152 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(19), ch)

    # date_facture : X_début=157, Y=24, 5mm/case, format JJMMAAAA
    date_facture = "31122025"
    for i, ch in enumerate(date_facture):
        x_centre = x_pt(157 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(24), ch)

    # NIR bénéficiaire : Y=45, X_début=60, espacement=5mm, 13 chiffres + 2 clé
    nir = "1850375108042"
    cle = "17"
    for i, ch in enumerate(nir):
        x_centre = x_pt(58 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(45), ch)
    for i, ch in enumerate(cle):
        x_centre = x_pt(58 + 13 * 5 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(45), ch)

    # date_naissance bénéficiaire : X=60, Y=52, 5mm/case, format JJMMAAAA
    date_naissance = "15031985"
    for i, ch in enumerate(date_naissance):
        x_centre = x_pt(58 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(52), ch)

    # code_organisme : X=152, Y=45, 5mm/case
    code_organisme = "013490000"
    for i, ch in enumerate(code_organisme):
        x_centre = x_pt(152 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(45), ch)

    # date_prescription : X=60, Y=140, 5mm/case, format JJMMAAAA
    date_prescription = "10032025"
    for i, ch in enumerate(date_prescription):
        x_centre = x_pt(58 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(140), ch)

    # date_accord_prea : X=158, Y=140, 5mm/case, format JJMMAAAA
    date_accord_prea = "15032025"
    for i, ch in enumerate(date_accord_prea):
        x_centre = x_pt(158 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(140), ch)

    # identifiant_prescripteur : X=58, Y=130, 5mm/case, max 9 caractères
    identifiant_prescr = "800123456"
    for i, ch in enumerate(identifiant_prescr[:9]):
        x_centre = x_pt(58 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(130), ch)

    # nom_pharmacien : X=20, Y=90, jusqu'à X=100
    c.drawString(x_pt(20), y_rl(90), "DUPONT Marie")

    # identifiant_pharm (FINESS) : X=20, Y=100, jusqu'à X=100
    c.drawString(x_pt(20), y_rl(100), "10012345678")

    # raison_sociale : X=110, Y=90, jusqu'à X=200
    c.drawString(x_pt(110), y_rl(90), "Pharmacie du Centre")

    # num_structure : X=110, Y=100, jusqu'à X=200
    c.drawString(x_pt(110), y_rl(100), "750123456")

    # case MALADIE : X=17, Y=145
    c.drawCentredString(x_pt(17), y_rl(145), "X")

    # case ALD : X=62, Y=152
    c.drawCentredString(x_pt(62), y_rl(152), "X")

    # case PREVENTION : X=103, Y=152
    c.drawCentredString(x_pt(103), y_rl(152), "X")

    # case AUTRE : X=125, Y=152
    c.drawCentredString(x_pt(125), y_rl(152), "X")

    # case AT/MP : X=17, Y=169
    c.drawCentredString(x_pt(17), y_rl(169), "X")

    # num_atmp : X=70, Y=169, 5mm/case, max 10 caractères
    num_atmp = "2025/12345"
    for i, ch in enumerate(num_atmp[:10]):
        x_centre = x_pt(70 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(169), ch)

    # date_atmp : X=160, Y=169, 5mm/case, format JJMMAAAA
    date_atmp = "15062024"
    for i, ch in enumerate(date_atmp):
        x_centre = x_pt(157 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(169), ch)

    # LPP 10 lignes : Y départ=182, espacement=4mm
    lpp_data = [
        ("VER", "2280660", "50,00", "4,12"),
        ("MAT", "1137722", "23,50", "2,10"),
        ("ORT", "1137734", "15,80", "1,40"),
        ("PRO", "2281001", "78,00", "6,20"),
        ("MED", "2280500", "12,30", "0,98"),
        ("INF", "1138001", "45,00", "3,60"),
        ("CHI", "2280750", "33,20", "2,65"),
        ("BAN", "1139100", "8,90",  "0,71"),
        ("IMM", "2281500", "120,00","9,60"),
        ("DIA", "1140000", "67,50", "5,40"),
    ]
    for idx, (code, lpp, prix, base) in enumerate(lpp_data):
        y = 182 + idx * 4
        c.drawString(x_pt(15),       y_rl(y), code)
        c.drawString(x_pt(32),       y_rl(y), lpp)
        c.drawRightString(x_pt(86),  y_rl(y), prix)
        c.drawRightString(x_pt(113), y_rl(y), base)

    # case AMO (dispense_oblig) : X=90, Y=255
    c.drawCentredString(x_pt(90), y_rl(255), "X")

    # case AMC (dispense_compl) : X=186, Y=255
    c.drawCentredString(x_pt(186), y_rl(255), "X")

    # case impossibilité de signer : X=185, Y=267
    c.drawCentredString(x_pt(186), y_rl(267), "X")

    # montant_total : X=108, Y=246, 5mm/case, format NNNNNN
    montant_total = "005510"  # 4 chiffres entiers + 2 décimaux, virgule déjà dans le cerfa
    for i, ch in enumerate(montant_total):
        x_centre = x_pt(108 + i * 5 + 2.5)
        c.drawCentredString(x_centre, y_rl(246), ch)

    c.save()
    buf.seek(0)
    return buf

def main():
    reader = PdfReader(PDF_MODELE)
    page = reader.pages[0]

    couche_buf = creer_couche_test()
    couche_reader = PdfReader(couche_buf)
    page.merge_page(couche_reader.pages[0])

    writer = PdfWriter()
    writer.add_page(page)
    with open(PDF_SORTIE, "wb") as f:
        writer.write(f)

    print(f"Test généré : {PDF_SORTIE}")

if __name__ == "__main__":
    main()
