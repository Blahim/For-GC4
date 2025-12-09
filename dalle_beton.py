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

# Building / civil theme
BUILDING_ACCENT = '#d97706'   # safety orange
CONCRETE_BG = '#f2f4f6'       # light concrete
CARD_BG = '#ffffff'
TEXT = '#1F2937'
SUBTEXT = '#475569'


def _shade_color(hexcol, factor=0.9):
    """Return a darker (factor<1) or lighter (factor>1) hex color."""
    hexcol = hexcol.lstrip('#')
    if len(hexcol) != 6:
        return hexcol
    r = int(hexcol[0:2], 16)
    g = int(hexcol[2:4], 16)
    b = int(hexcol[4:6], 16)
    r = max(0, min(255, int(r * factor)))
    g = max(0, min(255, int(g * factor)))
    b = max(0, min(255, int(b * factor)))
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)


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
    def __init__(self, master, text='', command=None, radius=10, padding=(12, 8), bg=PRIMARY, fg='white', variant='primary', **kwargs):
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
        self.variant = variant
        self.fg = fg
        # determine base background and border based on variant
        if variant == 'primary':
            self.base_bg = bg
            self.border_color = bg
            self.base_fg = fg
        else:
            # secondary: transparent fill and colored border
            self.base_bg = parent_bg
            self.border_color = bg
            self.base_fg = bg
        self.bg = self.base_bg
        self.text = text
        # hover colors
        if self.variant == 'primary':
            self.hover_bg = _shade_color(self.base_bg, 0.85)
        else:
            self.hover_bg = _shade_color(self.border_color, 1.15)

        self._draw()
        self.bind('<Button-1>', lambda e: self._on_click())
        self.bind('<Enter>', lambda e: self._on_enter())
        self.bind('<Leave>', lambda e: self._on_leave())
        self.bind('<Enter>', lambda e: self.config(cursor='hand2'))

    def _draw(self):
        self.delete('all')
        w = self.padding[0] * 2 + 8 * len(self.text)
        h = self.padding[1] * 2 + 12
        self.config(width=w, height=h)
        x1, y1, x2, y2 = 2, 2, w-2, h-2
        r = self.radius
        # rounded rectangle
        self.create_arc(x1, y1, x1+2*r, y1+2*r, start=90, extent=90, fill=self.bg, outline=self.border_color)
        self.create_arc(x2-2*r, y1, x2, y1+2*r, start=0, extent=90, fill=self.bg, outline=self.border_color)
        self.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, fill=self.bg, outline=self.border_color)
        self.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, fill=self.bg, outline=self.border_color)
        self.create_rectangle(x1+r, y1, x2-r, y2, fill=self.bg, outline=self.border_color)
        self.create_rectangle(x1, y1+r, x2, y2-r, fill=self.bg, outline=self.border_color)
        # text
        self.create_text((w/2, h/2), text=self.text, fill=self.fg, font=('Segoe UI', 10, 'bold'))

    def _on_enter(self):
        # hover behavior
        self.bg = self.hover_bg
        # for secondary, change fg to white for contrast
        if self.variant != 'primary':
            self.fg = 'white'
        self._draw()

    def _on_leave(self):
        self.bg = self.base_bg
        if self.variant != 'primary':
            self.fg = self.base_fg
        self._draw()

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
        self._last_multi_volumes = None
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
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), foreground=TEXT, background=BG)
        style.configure('Sub.TLabel', font=('Segoe UI', 10, 'normal'), foreground=SUBTEXT)
        # Card labels (on white card backgrounds)
        style.configure('Card.TLabel', background=CARD_BG, foreground=TEXT, font=('Segoe UI', 11))
        style.configure('Card.Title.TLabel', background=CARD_BG, foreground=BUILDING_ACCENT, font=('Segoe UI', 12, 'bold'))
        # Button styles: primary and secondary
        style.configure('Primary.TButton', font=('Segoe UI', 10, 'bold'), foreground='white', background=PRIMARY, padding=8)
        style.map('Primary.TButton', background=[('active', _shade_color(PRIMARY, 0.9))])
        style.configure('Secondary.TButton', font=('Segoe UI', 10), foreground=PRIMARY, background=BG, padding=6)
        style.map('Secondary.TButton', background=[('active', _shade_color(BG, 0.98))])

    def _build_ui(self):
        # Header (polished, concrete background)
        header = tk.Frame(self, bg=CONCRETE_BG)
        header.place(relx=0.02, rely=0.02, relwidth=0.96, height=80)
        # left accent bar
        accent = tk.Frame(header, bg=BUILDING_ACCENT, width=10)
        accent.pack(side='left', fill='y', padx=(0,12))
        title_frame = tk.Frame(header, bg=CONCRETE_BG)
        title_frame.pack(side='left', fill='both', expand=True)
        tk.Label(title_frame, text='🏗️  Calcul des matériaux pour une dalle en béton', bg=CONCRETE_BG, fg=TEXT, font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        tk.Label(title_frame, text='Saisissez les dimensions pour obtenir volume et matériaux nécessaires', bg=CONCRETE_BG, fg=SUBTEXT, font=('Segoe UI', 10)).pack(anchor='w')

        # Minimal header decoration (no toolbar) — keep header clean for the new design
        decor = tk.Frame(header, bg=CONCRETE_BG, width=24)
        decor.pack(side='right', padx=8, pady=6)

        # Notebook
        nb = ttk.Notebook(self)
        nb.place(relx=0.02, rely=0.16, relwidth=0.96, relheight=0.78)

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
        parent.configure(padding=8)
        # Sidebar on the left (controls) and large content area on the right (results)
        sidebar = tk.Frame(parent, bg=CONCRETE_BG)
        sidebar.place(relx=0.02, rely=0.02, relwidth=0.28, relheight=0.94)
        content = tk.Frame(parent, bg=BG)
        content.place(relx=0.32, rely=0.02, relwidth=0.66, relheight=0.94)

        # Sidebar inputs
        pad = {'padx': 10, 'pady': 8}
        ttk.Label(sidebar, text='Longueur L (m)').pack(anchor='w', **pad)
        self.s_L = ttk.Entry(sidebar, font=('Segoe UI', 11))
        self.s_L.pack(fill='x', padx=10)

        ttk.Label(sidebar, text='Largeur l (m)').pack(anchor='w', **pad)
        self.s_l = ttk.Entry(sidebar, font=('Segoe UI', 11))
        self.s_l.pack(fill='x', padx=10)

        ttk.Label(sidebar, text='Épaisseur e (cm ou m)').pack(anchor='w', **pad)
        self.s_e = ttk.Entry(sidebar, font=('Segoe UI', 11))
        self.s_e.pack(fill='x', padx=10)

        # Actions in sidebar
        ttk.Separator(sidebar).pack(fill='x', pady=(8,12))
        self.calc_btn = ttk.Button(sidebar, text='Calculer', command=self._calc_single, style='Primary.TButton')
        self.calc_btn.pack(pady=(0,8), padx=10, fill='x')
        self.reset_btn = ttk.Button(sidebar, text='Réinitialiser', command=self._reset_single, style='Secondary.TButton')
        self.reset_btn.pack(pady=(0,8), padx=10, fill='x')
        self.start_multi_btn = ttk.Button(sidebar, text='Multi-dalles', command=self._start_multi, style='Secondary.TButton')
        self.start_multi_btn.pack(pady=(0,8), padx=10, fill='x')

        # Content area: results
        ttk.Label(content, text='Résultats', style='Title.TLabel').pack(anchor='w', padx=12, pady=(8,4))
        self.result_container = ttk.Frame(content)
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

    def _make_card(self, parent):
        # card with subtle shadow: a slightly darker shadow frame with the white card inside
        shadow = tk.Frame(parent, bg=_shade_color(CARD_BG, 0.97), bd=0)
        shadow.pack(fill='both', expand=True, padx=6, pady=8)
        card = tk.Frame(shadow, bg=CARD_BG, bd=0)
        card.pack(fill='both', expand=True, padx=2, pady=2)
        left_accent = tk.Frame(card, bg=BUILDING_ACCENT, width=10)
        left_accent.pack(side='left', fill='y')
        content = tk.Frame(card, bg=CARD_BG)
        content.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        return card, content

    def _material_icon(self, parent, kind, size=22):
        """Return a small Canvas widget drawing a simple icon for the material kind.
        Kinds: 'cement', 'sand', 'gravel'."""
        c = tk.Canvas(parent, width=size, height=size, bg=CARD_BG, highlightthickness=0)
        # make slightly larger icons look crisp
        if kind == 'cement':
            # bag with label and darker base
            pad = 3
            c.create_rectangle(pad, size*0.35, size-pad, size-pad, fill='#9CA3AF', outline='#6B7280')
            c.create_polygon(pad, size*0.35, size/2, pad, size-pad, size*0.35, fill='#9CA3AF', outline='#6B7280')
            c.create_rectangle(size*0.38, size*0.55, size*0.62, size*0.75, fill='#6B7280', outline='')
            c.create_text(size/2, size*0.6, text='C', fill='white', font=('Segoe UI', 8, 'bold'))
        elif kind == 'sand':
            # pile with a few grains
            c.create_polygon(size*0.12, size*0.85, size*0.5, size*0.25, size*0.88, size*0.85, fill='#FDE68A', outline='#D97706')
            for x in (size*0.35, size*0.5, size*0.65):
                c.create_oval(x-1.5, size*0.72, x+1.5, size*0.76, fill='#F59E0B', outline='')
        elif kind == 'gravel':
            # small stones with shadows
            stones = ((4,6,9,11),(10,4,15,9),(6,12,11,17))
            for (x1,y1,x2,y2) in stones:
                c.create_oval(x1, y1, x2, y2, fill='#9CA3AF', outline='#6B7280')
                c.create_oval(x1+1, y1+1, x2+1, y2+1, fill='#94A3B8', outline='')
        elif kind == 'water':
            # a droplet
            c.create_oval(size*0.25, size*0.25, size*0.75, size*0.75, fill='#60A5FA', outline='#2563EB')
            c.create_polygon(size*0.5, size*0.08, size*0.7, size*0.4, size*0.3, size*0.4, fill='#60A5FA', outline='')
        else:
            c.create_rectangle(2,2,size-2,size-2, outline='#6B7280')
        return c

    def _add_material_row(self, content, kind, text):
        # row with icon and label, on card background
        row = tk.Frame(content, bg=CARD_BG)
        icon = self._material_icon(row, kind, size=22)
        icon.pack(side='left')
        lbl = ttk.Label(row, text=text, style='Card.TLabel')
        lbl.pack(side='left', padx=8)
        row.pack(anchor='w', pady=4, fill='x')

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
        card, content = self._make_card(self.result_container)
        # Title plus prominent
        ttk.Label(content, text=f"Volume de béton : {res['volume']:.3f} m³", style='Card.Title.TLabel').pack(anchor='w', pady=(0,6))
        # Material rows with icons
        self._add_material_row(content, 'cement', f"Ciment : {math.ceil(res['ciment']):d} sacs (≈ {res['ciment']:.2f})")
        self._add_material_row(content, 'sand', f"Sable : {res['sable']:.3f} m³")
        self._add_material_row(content, 'gravel', f"Gravier : {res['gravier']:.3f} m³")
        self._add_material_row(content, 'water', f"Eau : {res['eau']:.1f} L")

    # ------------------ Multi tab ------------------
    def _build_multi_tab(self, parent):
        parent.configure(padding=8)
        sidebar = tk.Frame(parent, bg=CONCRETE_BG)
        sidebar.place(relx=0.02, rely=0.02, relwidth=0.28, relheight=0.94)
        content = tk.Frame(parent, bg=BG)
        content.place(relx=0.32, rely=0.02, relwidth=0.66, relheight=0.94)

        # Sidebar controls for multi
        ttk.Label(sidebar, text='Nombre de dalles').pack(anchor='w', padx=10, pady=(12,6))
        self.multi_n = ttk.Entry(sidebar, width=8)
        self.multi_n.pack(anchor='w', padx=10)
        self.start_multi_btn = ttk.Button(sidebar, text='Démarrer', command=self._start_multi, style='Primary.TButton')
        self.start_multi_btn.pack(pady=12, padx=10, fill='x')

        # Content area: list of volumes / results
        self.multi_frame = ttk.Frame(content)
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
        self._last_multi_volumes = volumes
        # show
        for w in self.multi_frame.winfo_children():
            w.destroy()
        # Card with list of volumes
        card, content = self._make_card(self.multi_frame)
        ttk.Label(content, text='Volumes individuels :', style='Card.Title.TLabel').pack(anchor='w', pady=(0,6))
        for idx, v in enumerate(volumes, 1):
            ttk.Label(content, text=f'• Dalle {idx} : {v:.3f} m³', style='Card.TLabel').pack(anchor='w', pady=2)
        ttk.Separator(content).pack(fill='x', pady=8)
        ttk.Label(content, text=f'Total : {total:.3f} m³', style='Card.Title.TLabel').pack(anchor='w', pady=(0,6))
        # icons + material rows
        self._add_material_row(content, 'cement', f"Ciment : {math.ceil(res['ciment']):d} sacs")
        self._add_material_row(content, 'sand', f"Sable : {res['sable']:.3f} m³")
        self._add_material_row(content, 'gravel', f"Gravier : {res['gravier']:.3f} m³")
        self._add_material_row(content, 'water', f"Eau : {res['eau']:.1f} L")

    # ------------------ Cost tab ------------------
    def _build_cost_tab(self, parent):
        parent.configure(padding=8)
        sidebar = tk.Frame(parent, bg=CONCRETE_BG)
        sidebar.place(relx=0.02, rely=0.02, relwidth=0.28, relheight=0.94)
        content = tk.Frame(parent, bg=BG)
        content.place(relx=0.32, rely=0.02, relwidth=0.66, relheight=0.94)

        # Sidebar cost inputs
        pad = {'padx': 10, 'pady': 6}
        ttk.Label(sidebar, text='Volume total (m³)').pack(anchor='w', **pad)
        self.cost_vol = ttk.Entry(sidebar)
        self.cost_vol.pack(fill='x', padx=10)

        ttk.Label(sidebar, text='Prix sac ciment (€)').pack(anchor='w', **pad)
        self.cost_ciment = ttk.Entry(sidebar)
        self.cost_ciment.pack(fill='x', padx=10)

        ttk.Label(sidebar, text='Prix sable €/m³').pack(anchor='w', **pad)
        self.cost_sable = ttk.Entry(sidebar)
        self.cost_sable.pack(fill='x', padx=10)

        ttk.Label(sidebar, text='Prix gravier €/m³').pack(anchor='w', **pad)
        self.cost_gravier = ttk.Entry(sidebar)
        self.cost_gravier.pack(fill='x', padx=10)

        # Sidebar actions
        ttk.Separator(sidebar).pack(fill='x', pady=(8,12))
        use_last = ttk.Button(sidebar, text='Utiliser dernier résultat', command=self._use_last_result, style='Secondary.TButton')
        use_last.pack(padx=10, pady=(0,8), fill='x')
        est_btn = ttk.Button(sidebar, text='Calculer coût', command=self._calc_cost, style='Primary.TButton')
        est_btn.pack(padx=10, pady=(0,8), fill='x')

        # Content area: cost output
        self.cost_out = ttk.Frame(content)
        self.cost_out.pack(fill='both', expand=True, padx=12, pady=12)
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
        card, content = self._make_card(self.cost_out)
        ttk.Label(content, text='Détail des coûts', style='Card.Title.TLabel').pack(anchor='w', pady=(0,6))
        # cost lines with icons
        self._add_material_row(content, 'cement', f"Ciment: {res['ciment']:.2f} sacs × {p_ciment:.2f} € = {cost_c:.2f} €")
        self._add_material_row(content, 'sand', f"Sable : {res['sable']:.3f} m³ × {p_sable:.2f} € = {cost_s:.2f} €")
        self._add_material_row(content, 'gravel', f"Gravier: {res['gravier']:.3f} m³ × {p_gravier:.2f} € = {cost_g:.2f} €")
        ttk.Separator(content).pack(fill='x', pady=8)
        ttk.Label(content, text=f"Coût total estimé : {total:.2f} €", style='Card.Title.TLabel').pack(anchor='w')

    def _export_pdf(self):
        # Gather report data
        path = filedialog.asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF', '*.pdf')])
        if not path:
            return
        # Prepare text fallback if reportlab not installed
        try:
            from reportlab.pdfgen import canvas  # type: ignore[import]
        except Exception:
            canvas = None

        # Use it guarded
        if canvas is None:
            messagebox.showwarning('Attention', 'reportlab non disponible. Installation: pip install reportlab')
            return
        c = canvas.Canvas(path)
        y = 800
        c.setFont('Helvetica-Bold', 14)
        c.drawString(40, y, 'Calcul matériaux - Dalle en béton')
        y -= 30
        # Last single result
        if self._last_result:
            res = self._last_result
            c.setFont('Helvetica-Bold', 12)
            c.drawString(40, y, 'Dernier résultat:')
            y -= 18
            c.setFont('Helvetica', 10)
            c.drawString(60, y, f"Volume: {res['volume']:.3f} m³")
            y -= 14
            c.drawString(60, y, f"Ciment: {res['ciment']:.2f} sacs")
            y -= 14
            c.drawString(60, y, f"Sable: {res['sable']:.3f} m³")
            y -= 14
            c.drawString(60, y, f"Gravier: {res['gravier']:.3f} m³")
            y -= 14
            c.drawString(60, y, f"Eau: {res['eau']:.1f} L")
            y -= 20
        # Multi volumes
        if getattr(self, '_last_multi_volumes', None):
            c.setFont('Helvetica-Bold', 12)
            c.drawString(40, y, 'Multi-dalles:')
            y -= 16
            c.setFont('Helvetica', 10)
            for i, v in enumerate(self._last_multi_volumes, 1):
                c.drawString(60, y, f'Dalle {i}: {v:.3f} m³')
                y -= 12
            y -= 6
        # Cost (recompute from current fields if set)
        try:
            vol = float(self.cost_vol.get())
            p_c = float(self.cost_ciment.get() or 0)
            p_s = float(self.cost_sable.get() or 0)
            p_g = float(self.cost_gravier.get() or 0)
            cost_res = calculer_materiaux(vol)
            cc = cost_res['ciment'] * p_c
            cs = cost_res['sable'] * p_s
            cg = cost_res['gravier'] * p_g
            total_cost = cc + cs + cg
            c.setFont('Helvetica-Bold', 12)
            c.drawString(40, y, 'Estimation coût:')
            y -= 16
            c.setFont('Helvetica', 10)
            c.drawString(60, y, f"Ciment: {cost_res['ciment']:.2f} sacs × {p_c:.2f} € = {cc:.2f} €")
            y -= 14
            c.drawString(60, y, f"Sable: {cost_res['sable']:.3f} m³ × {p_s:.2f} € = {cs:.2f} €")
            y -= 14
            c.drawString(60, y, f"Gravier: {cost_res['gravier']:.3f} m³ × {p_g:.2f} € = {cg:.2f} €")
            y -= 14
            c.drawString(60, y, f"Total estimé: {total_cost:.2f} €")
            y -= 14
        except Exception:
            pass
        c.save()
        messagebox.showinfo('Exporté', f'PDF enregistré: {path}')

    def _export_text_csv(self):
        """Export last results and cost as CSV or text depending on chosen extension."""
        path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv'), ('Text', '*.txt')])
        if not path:
            return
        try:
            if path.lower().endswith('.csv'):
                import csv
                with open(path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Item', 'Quantity', 'Unit'])
                    if self._last_result:
                        res = self._last_result
                        writer.writerow(['Volume', f"{res['volume']:.3f}", 'm3'])
                        writer.writerow(['Ciment', f"{res['ciment']:.2f}", 'sacs'])
                        writer.writerow(['Sable', f"{res['sable']:.3f}", 'm3'])
                        writer.writerow(['Gravier', f"{res['gravier']:.3f}", 'm3'])
                        writer.writerow(['Eau', f"{res['eau']:.1f}", 'L'])
                    if getattr(self, '_last_multi_volumes', None):
                        writer.writerow([])
                        writer.writerow(['Multi-dalles'])
                        for i, v in enumerate(self._last_multi_volumes, 1):
                            writer.writerow([f'Dalle {i}', f"{v:.3f}", 'm3'])
                    try:
                        vol = float(self.cost_vol.get())
                        p_c = float(self.cost_ciment.get() or 0)
                        p_s = float(self.cost_sable.get() or 0)
                        p_g = float(self.cost_gravier.get() or 0)
                        cost_res = calculer_materiaux(vol)
                        cc = cost_res['ciment'] * p_c
                        cs = cost_res['sable'] * p_s
                        cg = cost_res['gravier'] * p_g
                        writer.writerow([])
                        writer.writerow(['Coût', 'Montant', '€'])
                        writer.writerow(['Ciment', f"{cc:.2f}", '€'])
                        writer.writerow(['Sable', f"{cs:.2f}", '€'])
                        writer.writerow(['Gravier', f"{cg:.2f}", '€'])
                        writer.writerow(['Total', f"{cc+cs+cg:.2f}", '€'])
                    except Exception:
                        pass
                messagebox.showinfo('Exporté', f'CSV enregistré: {path}')
            else:
                txt_path = path if path.lower().endswith('.txt') else path + '.txt'
                with open(txt_path, 'w', encoding='utf-8') as f:
                    if self._last_result:
                        res = self._last_result
                        f.write('Dernier résultat:\n')
                        f.write(f"  Volume: {res['volume']:.3f} m³\n")
                        f.write(f"  Ciment: {res['ciment']:.2f} sacs\n")
                        f.write(f"  Sable: {res['sable']:.3f} m³\n")
                        f.write(f"  Gravier: {res['gravier']:.3f} m³\n")
                        f.write(f"  Eau: {res['eau']:.1f} L\n\n")
                    if getattr(self, '_last_multi_volumes', None):
                        f.write('Multi-dalles:\n')
                        for i, v in enumerate(self._last_multi_volumes, 1):
                            f.write(f"  Dalle {i}: {v:.3f} m³\n")
                        f.write('\n')
                    try:
                        vol = float(self.cost_vol.get())
                        p_c = float(self.cost_ciment.get() or 0)
                        p_s = float(self.cost_sable.get() or 0)
                        p_g = float(self.cost_gravier.get() or 0)
                        cost_res = calculer_materiaux(vol)
                        cc = cost_res['ciment'] * p_c
                        cs = cost_res['sable'] * p_s
                        cg = cost_res['gravier'] * p_g
                        total_cost = cc + cs + cg
                        f.write('Estimation coût:\n')
                        f.write(f"  Ciment: {cost_res['ciment']:.2f} sacs × {p_c:.2f} € = {cc:.2f} €\n")
                        f.write(f"  Sable: {cost_res['sable']:.3f} m³ × {p_s:.2f} € = {cs:.2f} €\n")
                        f.write(f"  Gravier: {cost_res['gravier']:.3f} m³ × {p_g:.2f} € = {cg:.2f} €\n")
                        f.write(f"  Total estimé: {total_cost:.2f} €\n")
                    except Exception:
                        pass
                messagebox.showinfo('Exporté', f'Report saved as text: {txt_path}')
        except Exception as e:
            messagebox.showerror('Erreur', str(e))

    def _copy_to_clipboard(self):
        """Copy the last result and cost estimate into the system clipboard."""
        if not self._last_result:
            messagebox.showinfo('Info', 'Aucun résultat à copier')
            return
        lines = []
        res = self._last_result
        lines.append(f"Volume: {res['volume']:.3f} m³")
        lines.append(f"Ciment: {res['ciment']:.2f} sacs")
        lines.append(f"Sable: {res['sable']:.3f} m³")
        lines.append(f"Gravier: {res['gravier']:.3f} m³")
        lines.append(f"Eau: {res['eau']:.1f} L")
        if getattr(self, '_last_multi_volumes', None):
            lines.append('')
            lines.append('Multi-dalles:')
            for i, v in enumerate(self._last_multi_volumes, 1):
                lines.append(f" Dalle {i}: {v:.3f} m³")
        try:
            vol = float(self.cost_vol.get())
            p_c = float(self.cost_ciment.get() or 0)
            p_s = float(self.cost_sable.get() or 0)
            p_g = float(self.cost_gravier.get() or 0)
            cost_res = calculer_materiaux(vol)
            cc = cost_res['ciment'] * p_c
            cs = cost_res['sable'] * p_s
            cg = cost_res['gravier'] * p_g
            lines.append('')
            lines.append('Estimation coût:')
            lines.append(f" Ciment: {cc:.2f} €")
            lines.append(f" Sable: {cs:.2f} €")
            lines.append(f" Gravier: {cg:.2f} €")
            lines.append(f" Total: {cc+cs+cg:.2f} €")
        except Exception:
            pass
        txt = '\n'.join(lines)
        try:
            self.clipboard_clear()
            self.clipboard_append(txt)
            messagebox.showinfo('Copié', 'Données copiées dans le presse-papier')
        except Exception as e:
            messagebox.showerror('Erreur', str(e))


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
        f.grid(row=3, column=0, columnspan=2, pady=10, sticky='ew')
        f_left = ttk.Frame(f)
        f_left.pack(side='left')
        f_right = ttk.Frame(f)
        f_right.pack(side='right')
        ok = ttk.Button(f_left, text='OK', command=self._ok, style='Primary.TButton')
        ok.pack(side='left', padx=6)
        cancel = ttk.Button(f_right, text='Annuler', command=self._cancel, style='Secondary.TButton')
        cancel.pack(side='right', padx=6)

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
