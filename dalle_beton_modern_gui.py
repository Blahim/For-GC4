#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculateur de matériaux pour une dalle en béton - Interface Tkinter moderne

Fichier autonome (.py) fournissant :
- Dalle unique (saisie L, l, e)
- Plusieurs dalles (saisie répétée, totalisation)
- Estimation de coût (prix sac ciment, sable, gravier)

Design : thème sobre bleu/gris, boutons stylisés (arrondis), espaces bien placés.

Contraintes : pas de sortie console, gestion d'erreurs par dialogues.

Usage : python3 /tmp/dalle_beton_modern_gui.py
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox, font, filedialog

# -----------------------------
# Backend calculations
# -----------------------------

COEFF_CIMENT_SACS_PAR_M3 = 7.0
COEFF_SABLE_M3_PER_M3 = 0.5
COEFF_GRAVIER_M3_PER_M3 = 0.8
COEFF_EAU_L_PER_M3 = 180.0


def convertir_epaisseur(val_str):
    """Convertit l'épaisseur en m. Si >1 on suppose cm et on divise par 100."""
    v = float(val_str)
    if v <= 0:
        raise ValueError('L\'épaisseur doit être > 0')
    return v / 100.0 if v > 1 else v


def calculer_materiaux(volume_m3):
    """Retourne dict: volume, ciment(sacs float), sable(m3), gravier(m3), eau(L)."""
    return {
        'volume': volume_m3,
        'ciment': volume_m3 * COEFF_CIMENT_SACS_PAR_M3,
        'sable': volume_m3 * COEFF_SABLE_M3_PER_M3,
        'gravier': volume_m3 * COEFF_GRAVIER_M3_PER_M3,
        'eau': volume_m3 * COEFF_EAU_L_PER_M3,
    }


# -----------------------------
# Small modern styling helpers
# -----------------------------

PRIMARY = '#2B6CB0'   # blue
BG = '#F3F6F9'        # very light gray
CARD = '#FFFFFF'
TEXT = '#1F2937'
SUBTEXT = '#4B5563'


class RoundedButton(tk.Canvas):
    """Bouton personnalisé arrondi dessiné sur Canvas.

    Usage: RoundedButton(parent, text='Ok', command=fn)
    """
    def __init__(self, master, text='', command=None, radius=10, padding=(12, 8), bg=PRIMARY, fg='white', **kwargs):
        # Determine a safe background color from the parent; ttk widgets may not expose 'bg'
        try:
            parent_bg = master.cget('background')
        except Exception:
            try:
                parent_bg = master['bg']
            except Exception:
                parent_bg = BG
        tk.Canvas.__init__(self, master, highlightthickness=0, bg=parent_bg, **kwargs)
        self.radius = radius
        self.padding = padding
        self.command = command
        self.bg = bg
        self.fg = fg
        self.text = text
        self._draw()
        self.bind('<Button-1>', lambda e: self._on_click())
        self.bind('<Enter>', lambda e: self.config(cursor='hand2'))

    def _draw(self):
        self.delete('all')
        w = self.padding[0] * 2 + 8 * len(self.text)
        h = self.padding[1] * 2 + 12
        self.config(width=w, height=h)
        x1, y1, x2, y2 = 2, 2, w-2, h-2
        r = self.radius
        # rounded rectangle
        self.create_arc(x1, y1, x1+2*r, y1+2*r, start=90, extent=90, fill=self.bg, outline=self.bg)
        self.create_arc(x2-2*r, y1, x2, y1+2*r, start=0, extent=90, fill=self.bg, outline=self.bg)
        self.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, fill=self.bg, outline=self.bg)
        self.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, fill=self.bg, outline=self.bg)
        self.create_rectangle(x1+r, y1, x2-r, y2, fill=self.bg, outline=self.bg)
        self.create_rectangle(x1, y1+r, x2, y2-r, fill=self.bg, outline=self.bg)
        # text
        self.create_text((w/2, h/2), text=self.text, fill=self.fg, font=('Segoe UI', 10, 'bold'))

    def _on_click(self):
        if callable(self.command):
            self.command()


# -----------------------------
# GUI
# -----------------------------

class DalleGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Calculateur - Matériaux Dalle en Béton')
        self.configure(bg=BG)
        self.geometry('820x560')
        self._last_result = None  # store last materials dict
        self._last_volumes = None
        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use('clam')
        # Notebook
        style.configure('TNotebook', background=BG, borderwidth=0)
        style.configure('TNotebook.Tab', font=('Segoe UI', 10), padding=(12, 8))
        style.map('TNotebook.Tab', background=[('selected', CARD)])
        # Frames and Labels
        style.configure('Card.TFrame', background=CARD)
        style.configure('TLabel', background=BG, foreground=TEXT, font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 14, 'bold'), foreground=TEXT, background=BG)
        style.configure('Sub.TLabel', font=('Segoe UI', 10, 'normal'), foreground=SUBTEXT)

    def _build_ui(self):
        # Header
        header = ttk.Frame(self, padding=(18, 14), style='Card.TFrame')
        header.place(relx=0.02, rely=0.02, relwidth=0.96, height=70)
        ttk.Label(header, text='Calcul des matériaux pour une dalle en béton', style='Title.TLabel').pack(anchor='w')
        ttk.Label(header, text='Saisissez les dimensions pour obtenir volume et matériaux nécessaires', style='Sub.TLabel').pack(anchor='w')

        # Notebook
        nb = ttk.Notebook(self)
        nb.place(relx=0.02, rely=0.16, relwidth=0.96, relheight=0.78)

        # Menu actions (copy/export)
        menubar = tk.Menu(self)
        actions = tk.Menu(menubar, tearoff=0)
        actions.add_command(label='Copier dernier résumé', command=self._menu_copy_last)
        actions.add_command(label='Exporter derniers volumes CSV', command=self._menu_export_last)
        menubar.add_cascade(label='Actions', menu=actions)
        try:
            self.config(menu=menubar)
        except Exception:
            pass

        # Tabs
        tab_single = ttk.Frame(nb, style='Card.TFrame')
        tab_multi = ttk.Frame(nb, style='Card.TFrame')
        tab_cost = ttk.Frame(nb, style='Card.TFrame')

        nb.add(tab_single, text='Dalle unique')
        nb.add(tab_multi, text='Plusieurs dalles')
        nb.add(tab_cost, text='Estimation coût')

        self._build_single_tab(tab_single)
        self._build_multi_tab(tab_multi)
        self._build_cost_tab(tab_cost)

    # ------------------ Single tab ------------------
    def _build_single_tab(self, parent):
        parent.configure(padding=14)
        left = ttk.Frame(parent, style='Card.TFrame')
        left.place(relx=0.02, rely=0.02, relwidth=0.48, relheight=0.94)
        right = ttk.Frame(parent, style='Card.TFrame')
        right.place(relx=0.52, rely=0.02, relwidth=0.46, relheight=0.94)

        # Inputs
        pad = {'padx': 12, 'pady': 8}
        ttk.Label(left, text='Longueur L (m)').pack(anchor='w', **pad)
        self.s_L = ttk.Entry(left, font=('Segoe UI', 11))
        self.s_L.pack(fill='x', padx=12)

        ttk.Label(left, text='Largeur l (m)').pack(anchor='w', **pad)
        self.s_l = ttk.Entry(left, font=('Segoe UI', 11))
        self.s_l.pack(fill='x', padx=12)

        ttk.Label(left, text='Épaisseur e (cm ou m)').pack(anchor='w', **pad)
        self.s_e = ttk.Entry(left, font=('Segoe UI', 11))
        self.s_e.pack(fill='x', padx=12)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(pady=18)
        self.calc_btn = RoundedButton(btn_frame, text='Calculer', command=self._calc_single)
        self.calc_btn.pack(side='left', padx=8)
        self.reset_btn = RoundedButton(btn_frame, text='Réinitialiser', command=self._reset_single)
        self.reset_btn.bg = '#6B7280'  # gray for reset
        self.reset_btn._draw()
        self.reset_btn.pack(side='left', padx=8)

        # Result card
        ttk.Label(right, text='Résultats', style='Title.TLabel').pack(anchor='w', padx=12, pady=(8,4))
        self.result_container = ttk.Frame(right)
        self.result_container.pack(fill='both', expand=True, padx=12, pady=8)
        self._clear_results()

    def _reset_single(self):
        self.s_L.delete(0, 'end')
        self.s_l.delete(0, 'end')
        self.s_e.delete(0, 'end')
        self._clear_results()

    def _clear_results(self):
        for w in self.result_container.winfo_children():
            w.destroy()
        ttk.Label(self.result_container, text='Aucun calcul pour l\'instant', style='Sub.TLabel').pack(anchor='center', pady=20)

    def _calc_single(self):
        try:
            L = float(self.s_L.get())
            l = float(self.s_l.get())
            e = convertir_epaisseur(self.s_e.get())
            if L <= 0 or l <= 0 or e <= 0:
                raise ValueError('Dimensions doivent être strictement positives')
        except Exception as err:
            messagebox.showerror('Entrée invalide', str(err))
            return
        vol = L * l * e
        res = calculer_materiaux(vol)
        self._last_result = res
        self._show_results(res)

    def _show_results(self, res):
        for w in self.result_container.winfo_children():
            w.destroy()
        # Card-like result with clear grid and subtle colors
        card = tk.Frame(self.result_container, bg=CARD, bd=0)
        card.pack(fill='both', expand=True, padx=6, pady=6)
        # Header
        hdr = tk.Label(card, text='🔷  Résumé des matériaux', bg=CARD, fg=TEXT, font=('Segoe UI', 12, 'bold'))
        hdr.pack(anchor='w', pady=(8,4), padx=10)

        # Grid of key/value
        grid = tk.Frame(card, bg=CARD)
        grid.pack(fill='both', expand=True, padx=10, pady=6)

        def _row(label, value, row):
            lbl = tk.Label(grid, text=label, bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10))
            lbl.grid(row=row, column=0, sticky='w', padx=(0,6), pady=4)
            val = tk.Label(grid, text=value, bg=CARD, fg=TEXT, font=('Segoe UI', 11, 'bold'))
            val.grid(row=row, column=1, sticky='e', padx=(6,0), pady=4)

        _row('Volume de béton', f"{res['volume']:.3f} m³", 0)
        _row('Ciment', f"{math.ceil(res['ciment']):d} sacs (≈ {res['ciment']:.2f})", 1)
        _row('Sable', f"{res['sable']:.3f} m³", 2)
        _row('Gravier', f"{res['gravier']:.3f} m³", 3)
        _row('Eau', f"{res['eau']:.1f} L", 4)

        # Footer with subtle separator
        sep = ttk.Separator(card)
        sep.pack(fill='x', pady=(6,8), padx=8)
        note = tk.Label(card, text='Arrondi ciment : entier supérieur pour sécurité.', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 9))
        note.pack(anchor='w', padx=10, pady=(0,10))
        # copier button
        btnf = ttk.Frame(card)
        btnf.pack(fill='x', padx=10, pady=(0,12))
        copy_btn = RoundedButton(btnf, text='Copier', command=lambda: self._copy_to_clipboard(self._format_materials_text(res)))
        copy_btn.pack(side='right')

    def _format_materials_text(self, res):
        """Retourne un résumé texte utilisable pour copie/presse-papiers."""
        lines = []
        lines.append(f"Volume: {res['volume']:.3f} m3")
        lines.append(f"Ciment: {math.ceil(res['ciment']):d} sacs (≈ {res['ciment']:.2f})")
        lines.append(f"Sable: {res['sable']:.3f} m3")
        lines.append(f"Gravier: {res['gravier']:.3f} m3")
        lines.append(f"Eau: {res['eau']:.1f} L")
        return '\n'.join(lines)

    def _copy_to_clipboard(self, text):
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            messagebox.showinfo('Copié', 'Résumé copié dans le presse-papiers')
        except Exception as e:
            messagebox.showerror('Erreur', f'Impossible de copier: {e}')

    # ------------------ Multi tab ------------------
    def _build_multi_tab(self, parent):
        parent.configure(padding=14)
        top = ttk.Frame(parent)
        top.pack(fill='x', padx=12, pady=12)
        ttk.Label(top, text='Nombre de dalles').pack(side='left', padx=(0,8))
        self.multi_n = ttk.Entry(top, width=6)
        self.multi_n.pack(side='left')
        self.start_multi_btn = RoundedButton(top, text='Démarrer', command=self._start_multi)
        self.start_multi_btn.pack(side='left', padx=12)

        self.multi_frame = ttk.Frame(parent)
        self.multi_frame.pack(fill='both', expand=True, padx=12, pady=12)
        ttk.Label(self.multi_frame, text='Aucun calcul multiple effectué', style='Sub.TLabel').pack()

    def _start_multi(self):
        try:
            n = int(self.multi_n.get())
            if n <= 0:
                raise ValueError()
        except Exception:
            messagebox.showerror('Entrée invalide', 'Entrez un entier positif pour le nombre de dalles')
            return

        volumes = []
        for i in range(1, n+1):
            dlg = SlabDialog(self, i)
            self.wait_window(dlg.top)
            if dlg.cancelled:
                return
            volumes.append(dlg.volume)

        total = sum(volumes)
        res = calculer_materiaux(total)
        self._last_result = res
        self._last_volumes = volumes
        # show stylized card
        for w in self.multi_frame.winfo_children():
            w.destroy()
        card = tk.Frame(self.multi_frame, bg=CARD)
        card.pack(fill='both', expand=True, padx=8, pady=8)
        hdr = tk.Label(card, text='🔷  Résumé des dalles', bg=CARD, fg=TEXT, font=('Segoe UI', 12, 'bold'))
        hdr.pack(anchor='w', padx=10, pady=(8,4))

        listf = tk.Frame(card, bg=CARD)
        listf.pack(fill='x', padx=10)
        for idx, v in enumerate(volumes, 1):
            tk.Label(listf, text=f'Dalle {idx}', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=idx-1, column=0, sticky='w', pady=2)
            tk.Label(listf, text=f'{v:.3f} m³', bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=idx-1, column=1, sticky='e', pady=2)

        ttk.Separator(card).pack(fill='x', pady=8, padx=8)
        # actions: copy + export csv
        actionf = ttk.Frame(card)
        actionf.pack(fill='x', padx=10, pady=(6,10))
        copy_btn = RoundedButton(actionf, text='Copier', command=lambda: self._copy_to_clipboard(self._format_multi_text(volumes, res)))
        copy_btn.pack(side='right', padx=6)
        csv_btn = RoundedButton(actionf, text='Exporter CSV', command=lambda: self._export_multi_csv(volumes))
        csv_btn.pack(side='right', padx=6)

    def _format_multi_text(self, volumes, res):
        lines = ['Volumes individuels:']
        for i, v in enumerate(volumes, 1):
            lines.append(f'- Dalle {i}: {v:.3f} m3')
        lines.append('')
        lines.append(f"Total: {res['volume']:.3f} m3")
        lines.append(f"Ciment: {math.ceil(res['ciment']):d} sacs (≈ {res['ciment']:.2f})")
        lines.append(f"Sable: {res['sable']:.3f} m3")
        lines.append(f"Gravier: {res['gravier']:.3f} m3")
        lines.append(f"Eau: {res['eau']:.1f} L")
        return '\n'.join(lines)

    def _export_multi_csv(self, volumes):
        try:
            path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')], title='Enregistrer les volumes')
            if not path:
                return
            with open(path, 'w', encoding='utf-8') as f:
                f.write('index,volume_m3\n')
                for i, v in enumerate(volumes, 1):
                    f.write(f"{i},{v:.6f}\n")
            messagebox.showinfo('Exporté', f'CSV exporté vers: {path}')
        except Exception as e:
            messagebox.showerror('Erreur', f'Impossible d\'exporter CSV: {e}')
        grid = tk.Frame(card, bg=CARD)
        grid.pack(fill='both', expand=True, padx=10, pady=(0,8))
        tk.Label(grid, text='Total', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w')
        tk.Label(grid, text=f'{total:.3f} m³', bg=CARD, fg=TEXT, font=('Segoe UI', 11, 'bold')).grid(row=0, column=1, sticky='e')
        tk.Label(grid, text='Ciment', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{math.ceil(res['ciment']):d} sacs", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=1, column=1, sticky='e', pady=4)
        tk.Label(grid, text='Sable', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=2, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{res['sable']:.3f} m³", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=2, column=1, sticky='e', pady=4)
        tk.Label(grid, text='Gravier', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=3, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{res['gravier']:.3f} m³", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=3, column=1, sticky='e', pady=4)
        tk.Label(grid, text='Eau', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=4, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{res['eau']:.1f} L", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=4, column=1, sticky='e', pady=4)

    # ------------------ Cost tab ------------------
    def _build_cost_tab(self, parent):
        parent.configure(padding=14)
        frm = ttk.Frame(parent)
        frm.pack(fill='x', padx=12, pady=12)

        ttk.Label(frm, text='Volume total (m³)').grid(row=0, column=0, sticky='w', pady=6)
        self.cost_vol = ttk.Entry(frm)
        self.cost_vol.grid(row=0, column=1, sticky='ew', padx=8)

        ttk.Label(frm, text='Prix sac ciment (€)').grid(row=1, column=0, sticky='w', pady=6)
        self.cost_ciment = ttk.Entry(frm)
        self.cost_ciment.grid(row=1, column=1, sticky='ew', padx=8)

        ttk.Label(frm, text='Prix sable €/m³').grid(row=2, column=0, sticky='w', pady=6)
        self.cost_sable = ttk.Entry(frm)
        self.cost_sable.grid(row=2, column=1, sticky='ew', padx=8)

        ttk.Label(frm, text='Prix gravier €/m³').grid(row=3, column=0, sticky='w', pady=6)
        self.cost_gravier = ttk.Entry(frm)
        self.cost_gravier.grid(row=3, column=1, sticky='ew', padx=8)

        btns = ttk.Frame(parent)
        btns.pack(fill='x', padx=12, pady=(0,12))
        use_last = RoundedButton(btns, text='Utiliser dernier résultat', command=self._use_last_result)
        use_last.pack(side='left', padx=6)
        est_btn = RoundedButton(btns, text='Calculer coût', command=self._calc_cost)
        est_btn.pack(side='left', padx=6)

        self.cost_out = ttk.Frame(parent)
        self.cost_out.pack(fill='both', expand=True, padx=12, pady=6)
        ttk.Label(self.cost_out, text='Aucun coût calculé', style='Sub.TLabel').pack()

    def _use_last_result(self):
        if not self._last_result:
            messagebox.showinfo('Info', 'Aucun résultat précédent disponible')
            return
        self.cost_vol.delete(0, 'end')
        self.cost_vol.insert(0, f"{self._last_result['volume']:.3f}")

    def _calc_cost(self):
        try:
            vol = float(self.cost_vol.get())
            if vol < 0:
                raise ValueError()
            p_ciment = float(self.cost_ciment.get() or 0)
            p_sable = float(self.cost_sable.get() or 0)
            p_gravier = float(self.cost_gravier.get() or 0)
            if p_ciment < 0 or p_sable < 0 or p_gravier < 0:
                raise ValueError()
        except Exception:
            messagebox.showerror('Erreur', 'Vérifiez les champs (nombres >= 0 requis)')
            return
        res = calculer_materiaux(vol)
        cost_c = res['ciment'] * p_ciment
        cost_s = res['sable'] * p_sable
        cost_g = res['gravier'] * p_gravier
        total = cost_c + cost_s + cost_g

        for w in self.cost_out.winfo_children():
            w.destroy()
        card = tk.Frame(self.cost_out, bg=CARD)
        card.pack(fill='both', expand=True, padx=8, pady=8)
        tk.Label(card, text='Estimation de coût', bg=CARD, fg=TEXT, font=('Segoe UI', 12, 'bold')).pack(anchor='w', padx=10, pady=(8,4))
        grid = tk.Frame(card, bg=CARD)
        grid.pack(fill='both', expand=True, padx=10, pady=6)
        tk.Label(grid, text='Ciment', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w')
        tk.Label(grid, text=f"{res['ciment']:.2f} sacs × {p_ciment:.2f} €", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=0, column=1, sticky='e')
        tk.Label(grid, text='Sable', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{res['sable']:.3f} m³ × {p_sable:.2f} €", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=1, column=1, sticky='e', pady=4)
        tk.Label(grid, text='Gravier', bg=CARD, fg=SUBTEXT, font=('Segoe UI', 10)).grid(row=2, column=0, sticky='w', pady=4)
        tk.Label(grid, text=f"{res['gravier']:.3f} m³ × {p_gravier:.2f} €", bg=CARD, fg=TEXT, font=('Segoe UI', 10, 'bold')).grid(row=2, column=1, sticky='e', pady=4)
        ttk.Separator(card).pack(fill='x', pady=8, padx=8)
        tk.Label(card, text=f"Coût total estimé : {total:.2f} €", bg=CARD, fg=PRIMARY, font=('Segoe UI', 12, 'bold')).pack(anchor='w', padx=10, pady=(0,10))


class SlabDialog:
    """Dialogue modal pour saisir les dimensions d'une dalle."""
    def __init__(self, parent, index):
        self.top = tk.Toplevel(parent)
        self.top.transient(parent)
        # avoid grab_set() which can fail in some environments (window not viewable)
        try:
            self.top.grab_set()
        except Exception:
            pass
        self.top.title(f'Dalle {index} — dimensions')
        self.cancelled = False
        self.volume = 0.0

        ttk.Label(self.top, text='Longueur (m)').grid(row=0, column=0, padx=10, pady=8, sticky='w')
        self.eL = ttk.Entry(self.top)
        self.eL.grid(row=0, column=1, padx=10, pady=8)

        ttk.Label(self.top, text='Largeur (m)').grid(row=1, column=0, padx=10, pady=8, sticky='w')
        self.el = ttk.Entry(self.top)
        self.el.grid(row=1, column=1, padx=10, pady=8)

        ttk.Label(self.top, text='Épaisseur (cm ou m)').grid(row=2, column=0, padx=10, pady=8, sticky='w')
        self.ee = ttk.Entry(self.top)
        self.ee.grid(row=2, column=1, padx=10, pady=8)

        f = ttk.Frame(self.top)
        f.grid(row=3, column=0, columnspan=2, pady=10)
        ok = RoundedButton(f, text='OK', command=self._ok)
        ok.pack(side='left', padx=6)
        cancel = RoundedButton(f, text='Annuler', command=self._cancel)
        cancel.bg = '#6B7280'
        cancel._draw()
        cancel.pack(side='left', padx=6)

    def _ok(self):
        try:
            L = float(self.eL.get())
            l = float(self.el.get())
            e = convertir_epaisseur(self.ee.get())
            if L <= 0 or l <= 0 or e <= 0:
                raise ValueError()
        except Exception:
            messagebox.showerror('Erreur', 'Entrées invalides pour la dalle')
            return
        self.volume = L * l * e
        self.top.destroy()

    def _cancel(self):
        self.cancelled = True
        self.top.destroy()


def run_app():
    app = DalleGUI()
    app.mainloop()


if __name__ == '__main__':
    run_app()
