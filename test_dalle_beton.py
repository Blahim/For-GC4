#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calcul des matériaux pour une dalle en béton - Interface PyQt5
Auteur: Généré pour Moad HAKIM (Mini-projet 4ème année Génie Civil)
Fichier: calcul_dalle_pyqt5.py
"""

import sys
import math
from PyQt5.QtWidgets import (
    QApplication, QWidget, QTabWidget, QVBoxLayout, QFormLayout, QLineEdit,
    QLabel, QPushButton, QMessageBox, QSpinBox, QHBoxLayout, QDoubleSpinBox,
    QInputDialog, QGroupBox, QGridLayout
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# --------------------------
# Constantes / Ratios
# --------------------------
SACS_PAR_M3 = 7.0        # sacs de ciment par m³
SABLE_PAR_M3 = 0.5       # m³ sable par m³
GRAVIER_PAR_M3 = 0.8     # m³ gravier par m³
EAU_L_PAR_M3 = 180.0     # litres d'eau par m³

# --------------------------
# Fonctions utilitaires
# --------------------------
def convertir_epaisseur_en_m(e_value: float) -> float:
    """
    Détecte automatiquement l'unité de l'épaisseur :
    - Si e_value > 1  -> on considère que l'utilisateur a saisi des centimètres (cm)
    - Sinon           -> on considère que c'est en mètres (m)
    Retourne la valeur en mètres.
    """
    if e_value > 1:
        return e_value / 100.0
    return e_value

def calculer_materiaux(volume_m3: float) -> dict:
    """Calcul des matériaux pour un volume donné (en m3)."""
    sacs_ciment = math.ceil(volume_m3 * SACS_PAR_M3)
    volume_sable = volume_m3 * SABLE_PAR_M3
    volume_gravier = volume_m3 * GRAVIER_PAR_M3
    eau_litres = volume_m3 * EAU_L_PAR_M3
    return {
        "volume": volume_m3,
        "sacs_ciment": sacs_ciment,
        "sable_m3": volume_sable,
        "gravier_m3": volume_gravier,
        "eau_l": eau_litres
    }

def format_float(x: float, precision: int = 3) -> str:
    return f"{x:.{precision}f}"

# --------------------------
# Fenêtre principale PyQt5
# --------------------------
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Calculateur matériaux - Dalle béton")
        self.setMinimumSize(640, 480)
        self._init_ui()

    def _init_ui(self):
        # Police générale
        titre_font = QFont("Arial", 12, QFont.Bold)
        label_font = QFont("Arial", 10)

        layout_principal = QVBoxLayout(self)

        # Tabs
        tabs = QTabWidget()
        tabs.addTab(self._tab_un_dalle(), "1 Dalle")
        tabs.addTab(self._tab_plusieurs_dalles(), "Plusieurs dalles")
        tabs.addTab(self._tab_cout(), "Calcul coût (optionnel)")

        layout_principal.addWidget(tabs)

        # Stylesheet simple pour un look moderne
        self.setStyleSheet("""
            QWidget { background: #f4f7fb; font-family: Arial; }
            QTabWidget::pane { border: 0; }
            QLabel#title { font-size: 16px; color: #1b6ca8; }
            QGroupBox { border: 1px solid #dfe7ef; border-radius: 8px; margin-top: 8px; background: white; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px 0 3px; }
            QPushButton { 
                background-color: #1b6ca8; color: white; 
                padding: 8px 12px; border-radius: 8px; 
                font-weight: 600;
            }
            QPushButton#reset { background-color: #c94b4b; }
            QLineEdit, QSpinBox, QDoubleSpinBox { 
                padding: 6px; border: 1px solid #d0d7df; border-radius: 6px; background: #ffffff;
            }
        """)

    # --------------------------
    # Onglet 1 : Une seule dalle
    # --------------------------
    def _tab_un_dalle(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        group_inputs = QGroupBox("Dimensions de la dalle")
        form = QFormLayout()
        self.input_L = QDoubleSpinBox()
        self.input_L.setRange(0.01, 1000.0)
        self.input_L.setSingleStep(0.1)
        self.input_L.setSuffix(" m")
        form.addRow("Longueur L :", self.input_L)

        self.input_l = QDoubleSpinBox()
        self.input_l.setRange(0.01, 1000.0)
        self.input_l.setSingleStep(0.1)
        self.input_l.setSuffix(" m")
        form.addRow("Largeur l :", self.input_l)

        self.input_e = QDoubleSpinBox()
        self.input_e.setRange(0.001, 10000.0)
        self.input_e.setSingleStep(0.1)
        # on laisse sans suffixe car détection automatique (m ou cm)
        form.addRow("Épaisseur e (m ou cm) :", self.input_e)

        group_inputs.setLayout(form)
        layout.addWidget(group_inputs)

        # Boutons
        hbtn = QHBoxLayout()
        self.btn_calculer = QPushButton("Calculer")
        self.btn_calculer.clicked.connect(self.action_calculer_un)
        hbtn.addWidget(self.btn_calculer)

        self.btn_reset = QPushButton("Réinitialiser")
        self.btn_reset.setObjectName("reset")
        self.btn_reset.clicked.connect(self.action_reset_un)
        hbtn.addWidget(self.btn_reset)
        hbtn.addStretch()
        layout.addLayout(hbtn)

        # Résultats
        group_result = QGroupBox("Résultats")
        grid = QGridLayout()
        grid.addWidget(QLabel("Volume béton (m³) :"), 0, 0)
        self.lbl_volume = QLabel("-")
        grid.addWidget(self.lbl_volume, 0, 1)

        grid.addWidget(QLabel("Sacs de ciment (50 kg) :"), 1, 0)
        self.lbl_sacs = QLabel("-")
        grid.addWidget(self.lbl_sacs, 1, 1)

        grid.addWidget(QLabel("Volume sable (m³) :"), 2, 0)
        self.lbl_sable = QLabel("-")
        grid.addWidget(self.lbl_sable, 2, 1)

        grid.addWidget(QLabel("Volume gravier (m³) :"), 3, 0)
        self.lbl_gravier = QLabel("-")
        grid.addWidget(self.lbl_gravier, 3, 1)

        grid.addWidget(QLabel("Eau (L) :"), 4, 0)
        self.lbl_eau = QLabel("-")
        grid.addWidget(self.lbl_eau, 4, 1)

        group_result.setLayout(grid)
        layout.addWidget(group_result)

        return tab

    def action_calculer_un(self):
        try:
            L = float(self.input_L.value())
            l = float(self.input_l.value())
            e_raw = float(self.input_e.value())
            e_m = convertir_epaisseur_en_m(e_raw)

            if L <= 0 or l <= 0 or e_m <= 0:
                raise ValueError("Toutes les dimensions doivent être positives.")

            volume = L * l * e_m
            result = calculer_materiaux(volume)

            self.lbl_volume.setText(format_float(result["volume"], 3) + " m³")
            self.lbl_sacs.setText(f"{result['sacs_ciment']} sacs")
            self.lbl_sable.setText(format_float(result["sable_m3"], 3) + " m³")
            self.lbl_gravier.setText(format_float(result["gravier_m3"], 3) + " m³")
            self.lbl_eau.setText(format_float(result["eau_l"], 1) + " L")

        except Exception as exc:
            QMessageBox.warning(self, "Erreur de saisie", f"Entrée invalide :\n{exc}")

    def action_reset_un(self):
        self.input_L.setValue(0.0)
        self.input_l.setValue(0.0)
        self.input_e.setValue(0.0)
        self.lbl_volume.setText("-")
        self.lbl_sacs.setText("-")
        self.lbl_sable.setText("-")
        self.lbl_gravier.setText("-")
        self.lbl_eau.setText("-")

    # --------------------------
    # Onglet 2 : Plusieurs dalles
    # --------------------------
    def _tab_plusieurs_dalles(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        group = QGroupBox("Mode multi-dalles")
        gform = QFormLayout()

        self.spin_nb_dalles = QSpinBox()
        self.spin_nb_dalles.setRange(1, 200)
        self.spin_nb_dalles.setValue(2)
        gform.addRow("Nombre de dalles :", self.spin_nb_dalles)

        self.btn_saisir_dimensions = QPushButton("Saisir dimensions des dalles")
        self.btn_saisir_dimensions.clicked.connect(self.action_saisir_plusieurs)
        gform.addRow("", self.btn_saisir_dimensions)

        group.setLayout(gform)
        layout.addWidget(group)

        # Résultats totaux
        group_total = QGroupBox("Totaux")
        grid = QGridLayout()
        grid.addWidget(QLabel("Volume total (m³) :"), 0, 0)
        self.lbl_volume_total = QLabel("-")
        grid.addWidget(self.lbl_volume_total, 0, 1)

        grid.addWidget(QLabel("Sacs de ciment total :"), 1, 0)
        self.lbl_sacs_total = QLabel("-")
        grid.addWidget(self.lbl_sacs_total, 1, 1)

        grid.addWidget(QLabel("Sable total (m³) :"), 2, 0)
        self.lbl_sable_total = QLabel("-")
        grid.addWidget(self.lbl_sable_total, 2, 1)

        grid.addWidget(QLabel("Gravier total (m³) :"), 3, 0)
        self.lbl_gravier_total = QLabel("-")
        grid.addWidget(self.lbl_gravier_total, 3, 1)

        grid.addWidget(QLabel("Eau totale (L) :"), 4, 0)
        self.lbl_eau_total = QLabel("-")
        grid.addWidget(self.lbl_eau_total, 4, 1)

        group_total.setLayout(grid)
        layout.addWidget(group_total)

        # Reset bouton
        hbtn = QHBoxLayout()
        self.btn_reset_multi = QPushButton("Réinitialiser totaux")
        self.btn_reset_multi.clicked.connect(self.action_reset_multi)
        self.btn_reset_multi.setObjectName("reset")
        hbtn.addWidget(self.btn_reset_multi)
        hbtn.addStretch()
        layout.addLayout(hbtn)

        return tab

    def action_saisir_plusieurs(self):
        n = int(self.spin_nb_dalles.value())
        total_volume = 0.0
        # boucle GUI : on demande L, l, e pour chaque dalle via QInputDialog
        for i in range(1, n + 1):
            ok = False
            # Longueur
            while True:
                L_str, ok = QInputDialog.getText(self, "Saisie dalle",
                                                 f"Dalle {i}/{n} - Longueur L (m) :",
                                                 text="4.0")
                if not ok:
                    # utilisateur annule -> on arrête tout et on ne modifie rien
                    QMessageBox.information(self, "Annulé", "Saisie annulée par l'utilisateur.")
                    return
                try:
                    L = float(L_str)
                    if L <= 0:
                        raise ValueError()
                    break
                except Exception:
                    QMessageBox.warning(self, "Erreur", "Entrez une longueur positive (ex: 4.0).")

            # Largeur
            while True:
                l_str, ok = QInputDialog.getText(self, "Saisie dalle",
                                                 f"Dalle {i}/{n} - Largeur l (m) :",
                                                 text="3.0")
                if not ok:
                    QMessageBox.information(self, "Annulé", "Saisie annulée par l'utilisateur.")
                    return
                try:
                    l = float(l_str)
                    if l <= 0:
                        raise ValueError()
                    break
                except Exception:
                    QMessageBox.warning(self, "Erreur", "Entrez une largeur positive (ex: 3.0).")

            # Épaisseur
            while True:
                e_str, ok = QInputDialog.getText(self, "Saisie dalle",
                                                 f"Dalle {i}/{n} - Épaisseur e (m ou cm) :",
                                                 text="10")
                if not ok:
                    QMessageBox.information(self, "Annulé", "Saisie annulée par l'utilisateur.")
                    return
                try:
                    e_raw = float(e_str)
                    if e_raw <= 0:
                        raise ValueError()
                    e_m = convertir_epaisseur_en_m(e_raw)
                    break
                except Exception:
                    QMessageBox.warning(self, "Erreur", "Entrez une épaisseur positive (ex: 0.10 pour 10 cm ou 10 pour 10 cm).")

            volume_dalle = L * l * e_m
            total_volume += volume_dalle

        # calcul des totaux
        totals = calculer_materiaux(total_volume)
        self.lbl_volume_total.setText(format_float(totals["volume"], 3) + " m³")
        self.lbl_sacs_total.setText(f"{totals['sacs_ciment']} sacs")
        self.lbl_sable_total.setText(format_float(totals["sable_m3"], 3) + " m³")
        self.lbl_gravier_total.setText(format_float(totals["gravier_m3"], 3) + " m³")
        self.lbl_eau_total.setText(format_float(totals["eau_l"], 1) + " L")

    def action_reset_multi(self):
        self.lbl_volume_total.setText("-")
        self.lbl_sacs_total.setText("-")
        self.lbl_sable_total.setText("-")
        self.lbl_gravier_total.setText("-")
        self.lbl_eau_total.setText("-")
        self.spin_nb_dalles.setValue(2)

    # --------------------------
    # Onglet 3 : Calcul du coût
    # --------------------------
    def _tab_cout(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        group = QGroupBox("Entrer les prix")
        form = QFormLayout()

        self.input_prix_sac = QDoubleSpinBox()
        self.input_prix_sac.setRange(0.0, 1e6)
        self.input_prix_sac.setSingleStep(0.1)
        self.input_prix_sac.setPrefix("€ ")
        form.addRow("Prix d'un sac de ciment (50 kg) :", self.input_prix_sac)

        self.input_prix_sable = QDoubleSpinBox()
        self.input_prix_sable.setRange(0.0, 1e6)
        self.input_prix_sable.setSingleStep(1.0)
        self.input_prix_sable.setPrefix("€ ")
        form.addRow("Prix du sable (€/m³) :", self.input_prix_sable)

        self.input_prix_gravier = QDoubleSpinBox()
        self.input_prix_gravier.setRange(0.0, 1e6)
        self.input_prix_gravier.setSingleStep(1.0)
        self.input_prix_gravier.setPrefix("€ ")
        form.addRow("Prix du gravier (€/m³) :", self.input_prix_gravier)

        group.setLayout(form)
        layout.addWidget(group)

        # Calcul du coût pour un volume donné (on demande le volume ou on peut réutiliser dernier calcul)
        hbox = QHBoxLayout()
        self.input_volume_pour_cout = QDoubleSpinBox()
        self.input_volume_pour_cout.setRange(0.0, 1e6)
        self.input_volume_pour_cout.setSingleStep(0.1)
        self.input_volume_pour_cout.setSuffix(" m³")
        hbox.addWidget(QLabel("Volume pour estimation (m³) :"))
        hbox.addWidget(self.input_volume_pour_cout)
        layout.addLayout(hbox)

        hbtn = QHBoxLayout()
        self.btn_calc_cout = QPushButton("Calculer coût")
        self.btn_calc_cout.clicked.connect(self.action_calc_cout)
        hbtn.addWidget(self.btn_calc_cout)

        self.btn_remplir_depuis_un = QPushButton("Remplir depuis onglet 1 (volume)")
        self.btn_remplir_depuis_un.clicked.connect(self._remplir_volume_depuis_un)
        hbtn.addWidget(self.btn_remplir_depuis_un)

        hbtn.addStretch()
        layout.addLayout(hbtn)

        # Affichage coût
        group_res = QGroupBox("Résultats coût")
        g = QGridLayout()
        g.addWidget(QLabel("Coût ciment (€) :"), 0, 0)
        self.lbl_cout_ciment = QLabel("-")
        g.addWidget(self.lbl_cout_ciment, 0, 1)

        g.addWidget(QLabel("Coût sable (€) :"), 1, 0)
        self.lbl_cout_sable = QLabel("-")
        g.addWidget(self.lbl_cout_sable, 1, 1)

        g.addWidget(QLabel("Coût gravier (€) :"), 2, 0)
        self.lbl_cout_gravier = QLabel("-")
        g.addWidget(self.lbl_cout_gravier, 2, 1)

        g.addWidget(QLabel("Coût total (€) :"), 3, 0)
        self.lbl_cout_total = QLabel("-")
        g.addWidget(self.lbl_cout_total, 3, 1)

        group_res.setLayout(g)
        layout.addWidget(group_res)

        return tab

    def _remplir_volume_depuis_un(self):
        # récupère le volume calculé dans l'onglet 1 s'il existe
        txt = self.lbl_volume.text()
        if txt and txt != "-" and "m³" in txt:
            try:
                v = float(txt.replace("m³", "").strip())
                self.input_volume_pour_cout.setValue(v)
            except Exception:
                QMessageBox.warning(self, "Erreur", "Impossible de récupérer le volume depuis l'onglet 1.")
        else:
            QMessageBox.information(self, "Info", "Pas de volume disponible dans l'onglet 1. Calculez d'abord une dalle.")

    def action_calc_cout(self):
        try:
            volume = float(self.input_volume_pour_cout.value())
            if volume <= 0:
                raise ValueError("Volume doit être positif.")
            prix_sac = float(self.input_prix_sac.value())
            prix_sable = float(self.input_prix_sable.value())
            prix_gravier = float(self.input_prix_gravier.value())

            # recalculer quantités à partir du volume
            mats = calculer_materiaux(volume)
            # coût ciment : nombre de sacs * prix sac
            cout_ciment = mats["sacs_ciment"] * prix_sac
            cout_sable = mats["sable_m3"] * prix_sable
            cout_gravier = mats["gravier_m3"] * prix_gravier
            cout_total = cout_ciment + cout_sable + cout_gravier

            self.lbl_cout_ciment.setText("€ " + format_float(cout_ciment, 2))
            self.lbl_cout_sable.setText("€ " + format_float(cout_sable, 2))
            self.lbl_cout_gravier.setText("€ " + format_float(cout_gravier, 2))
            self.lbl_cout_total.setText("€ " + format_float(cout_total, 2))

        except Exception as exc:
            QMessageBox.warning(self, "Erreur", f"Calcul du coût impossible :\n{exc}")

# --------------------------
# Main
# --------------------------
def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
