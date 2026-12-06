import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from regula_dempster_shafer import DempsterShafer


NUME_SCENARII_AUTO = {
    "CaleLibera": "Drum Liber (Fara obstacole)",
    "ObstacolDinamic": "Obstacol in Miscare (Pieton / Vehicul)",
    "ObstacolStatic": "Obstacol Fix (Bariera / Obiect pe carosabil)"
}


class TabSenzori(tk.Frame):
    def __init__(self, parinte):
        super().__init__(parinte, bg="#F1F5F9")
        self.date_curente = None
        self.construieste_interfata()

    def construieste_interfata(self):
        card_fisier = tk.Frame(self, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=14)
        card_fisier.pack(fill="x", pady=(0, 14))

        top_bar = tk.Frame(card_fisier, bg="#FFFFFF")
        top_bar.pack(fill="x", pady=(0, 8))

        tk.Label(
            top_bar,
            text="1. Citiri curente de la senzorii vehiculului (Ultrasonic, Camera, LiDAR)",
            font=("Helvetica", 11, "bold"),
            bg="#FFFFFF",
            fg="#0F172A"
        ).pack(side="left")

        ttk.Button(top_bar, text="Evalueaza Drumul", style="Primary.TButton", command=self.calculeaza).pack(side="right")
        ttk.Button(top_bar, text="Incarca Alt Scenariu...", style="Secondary.TButton", command=self.alege_fisier).pack(side="right", padx=(0, 8))

        self.label_fisier = tk.Label(
            card_fisier,
            text="Scenariu incarcat: niciunul",
            font=("Helvetica", 9, "italic"),
            bg="#FFFFFF",
            fg="#64748B"
        )
        self.label_fisier.pack(anchor="w", pady=(0, 8))

        self.text_senzori = tk.Text(
            card_fisier,
            height=8,
            font=("Helvetica", 10),
            bg="#F8FAFC",
            fg="#1E293B",
            relief="solid",
            bd=1,
            padx=12,
            pady=8
        )
        self.text_senzori.pack(fill="x")

        card_rez = tk.Frame(self, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=14)
        card_rez.pack(fill="both", expand=True)

        top_rez = tk.Frame(card_rez, bg="#FFFFFF")
        top_rez.pack(fill="x", pady=(0, 10))

        self.banner_decizie = tk.Frame(top_rez, bg="#F1F5F9", padx=14, pady=10)
        self.banner_decizie.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.label_concluzie = tk.Label(
            self.banner_decizie,
            text="Recomandare Sistem: Apasati 'Evalueaza Drumul' pentru analiza.",
            font=("Helvetica", 11, "bold"),
            bg="#F1F5F9",
            fg="#334155"
        )
        self.label_concluzie.pack(anchor="w")

        box_acord = tk.Frame(top_rez, bg="#F8FAFC", padx=12, pady=6, highlightbackground="#E2E8F0", highlightthickness=1)
        box_acord.pack(side="right")

        self.label_acord = tk.Label(
            box_acord,
            text="Consens intre senzori: -",
            font=("Helvetica", 9, "bold"),
            bg="#F8FAFC",
            fg="#475569"
        )
        self.label_acord.pack(anchor="w")

        self.bara_acord = ttk.Progressbar(box_acord, length=190, mode="determinate", maximum=100)
        self.bara_acord.pack(pady=(4, 0))

        coloane = ("scenariu", "minim", "maxim", "incertitudine", "recomandare")
        self.tabel = ttk.Treeview(card_rez, columns=coloane, show="headings", style="Modern.Treeview", height=5)
        self.tabel.heading("scenariu", text="Situatie Detectata")
        self.tabel.heading("minim", text="Siguranta Confirmata")
        self.tabel.heading("maxim", text="Probabilitate Maxima")
        self.tabel.heading("incertitudine", text="Marja de Incertitudine")
        self.tabel.heading("recomandare", text="Actiune Recomandata")

        self.tabel.column("scenariu", width=250, anchor="w")
        self.tabel.column("minim", width=150, anchor="center")
        self.tabel.column("maxim", width=150, anchor="center")
        self.tabel.column("incertitudine", width=160, anchor="center")
        self.tabel.column("recomandare", width=220, anchor="w")

        self.tabel.tag_configure("par", background="#F8FAFC")
        self.tabel.tag_configure("impar", background="#FFFFFF")
        self.tabel.pack(fill="both", expand=True)

        cale_implicita = os.path.join("informatii", "senzori.json")
        if os.path.exists(cale_implicita):
            self.incarca_fisier(cale_implicita)

    def alege_fisier(self):
        cale = filedialog.askopenfilename(
            title="Selectati fisierul cu datele senzorilor",
            filetypes=[("Fisiere JSON", "*.json"), ("Toate fisierele", "*.*")]
        )
        if cale:
            self.incarca_fisier(cale)

    def incarca_fisier(self, cale):
        try:
            with open(cale, "r", encoding="utf-8") as f:
                date = json.load(f)

            self.date_curente = date
            self.label_fisier.config(text=f"Scenariu activ: {date.get('descriere', cale)}")

            self.text_senzori.delete("1.0", tk.END)
            for nume_sursa, intrari in date["surse"].items():
                self.text_senzori.insert(tk.END, f"• {nume_sursa}:\n")
                for item in intrari:
                    procent = float(item["masa"]) * 100
                    if len(item["ipoteza"]) == len(date["theta"]):
                        eticheta = "Incertitudine / Vizibilitate redusa"
                    else:
                        nume_lista = [NUME_SCENARII_AUTO.get(x, x) for x in item["ipoteza"]]
                        eticheta = " sau ".join(nume_lista)
                    self.text_senzori.insert(tk.END, f"    - {eticheta}: {procent:.0f}%\n")

        except Exception as e:
            messagebox.showerror("Eroare fisier", f"Nu s-a putut citi fisierul:\n{e}")

    def calculeaza(self):
        if not self.date_curente:
            messagebox.showwarning("Atentie", "Incarcati mai intai un fisier cu datele senzorilor!")
            return

        try:
            theta = self.date_curente["theta"]
            lista_obiecte = []

            for nume_sursa, intrari in self.date_curente["surse"].items():
                mase = {}
                for item in intrari:
                    fs = frozenset(item["ipoteza"])
                    mase[fs] = mase.get(fs, 0.0) + float(item["masa"])
                lista_obiecte.append(DempsterShafer(theta, mase))

            rezultat, conflicte = lista_obiecte[0].combina_multiple(lista_obiecte[1:])
            self.afiseaza_rezultate(rezultat, conflicte, theta)

        except ValueError as e:
            messagebox.showerror("Date invalide in fisier", str(e))
        except ZeroDivisionError:
            messagebox.showerror("Eroare senzori", "Senzorii ofera date complet contradictorii. Se recomanda oprirea vehiculului.")

    def afiseaza_rezultate(self, rezultat, conflicte, theta):
        for rand in self.tabel.get_children():
            self.tabel.delete(rand)

        for idx, stare in enumerate(theta):
            siguranta = rezultat.bel([stare]) * 100
            maxim = rezultat.pl([stare]) * 100
            incert = max(0.0, maxim - siguranta)

            if siguranta >= 60:
                actiune = "Franare imediata" if stare != "CaleLibera" else "Mentinere viteza"
            elif maxim >= 30:
                actiune = "Reducere viteza preventiv"
            else:
                actiune = "Ignora"

            tag = "par" if idx % 2 == 0 else "impar"
            self.tabel.insert("", tk.END, tags=(tag,), values=(
                NUME_SCENARII_AUTO.get(stare, stare),
                f"{siguranta:.1f}%",
                f"{maxim:.1f}%",
                f"± {incert:.1f}%",
                actiune
            ))

        conflict_max = max(conflicte) if conflicte else 0.0
        consens = max(0.0, (1.0 - conflict_max) * 100)
        self.label_acord.config(text=f"Consens intre senzori: {consens:.1f}%")
        self.bara_acord["value"] = consens

        castigator = max(theta, key=lambda ip: (rezultat.bel([ip]), rezultat.pl([ip])))
        bel_pct = rezultat.bel([castigator]) * 100
        pl_pct = rezultat.pl([castigator]) * 100

        if castigator == "CaleLibera":
            bg_alert, fg_alert = "#DCFCE7", "#166534"
            mesaj = f"DRUM LIBER: Cale degajata (Siguranta: {bel_pct:.1f}% - {pl_pct:.1f}%)"
        elif castigator == "ObstacolDinamic":
            bg_alert, fg_alert = "#FEF3C7", "#92400E"
            mesaj = f"ATENTIE: Obstacol in miscare detectat (Siguranta: {bel_pct:.1f}% - {pl_pct:.1f}%)"
        else:
            bg_alert, fg_alert = "#FEE2E2", "#991B1B"
            mesaj = f"PERICOL - FRANARE: Obstacol fix pe drum (Siguranta: {bel_pct:.1f}% - {pl_pct:.1f}%)"

        self.banner_decizie.config(bg=bg_alert)
        self.label_concluzie.config(text=mesaj, bg=bg_alert, fg=fg_alert)