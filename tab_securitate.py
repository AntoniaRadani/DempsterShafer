import tkinter as tk
from tkinter import ttk, messagebox
from regula_dempster_shafer import DempsterShafer


ETICHETE_UMANE = {
    frozenset(["Normal"]): "Activitate Normala (Fara risc)",
    frozenset(["Malware"]): "Infectie Malware / Virus",
    frozenset(["IntruziuneRetea"]): "Atac / Intruziune in Retea",
    frozenset(["Normal", "Malware"]): "Incert: Normal sau Malware",
    frozenset(["Normal", "IntruziuneRetea"]): "Incert: Normal sau Intruziune",
    frozenset(["Malware", "IntruziuneRetea"]): "Amenintare Confirmata (Malware / Intruziune)",
    frozenset(["Normal", "Malware", "IntruziuneRetea"]): "Nedeterminat / Fara date suficiente"
}

NUME_SCURTE = {
    "Normal": "Activitate Normala",
    "Malware": "Infectie Malware",
    "IntruziuneRetea": "Intruziune in Retea"
}


class TabSecuritate(tk.Frame):
    def __init__(self, parinte):
        super().__init__(parinte, bg="#F1F5F9")
        self.theta = ["Normal", "Malware", "IntruziuneRetea"]
        ds_temp = DempsterShafer(self.theta)
        self.submultimi = [s for s in ds_temp.genereaza_submultimi() if len(s) > 0]
        self.submultimi.sort(key=lambda s: (len(s), sorted(list(s))))

        self.intrari = {"Firewall": {}, "Antivirus": {}, "IDS": {}}
        self.label_sume = {}

        self.construieste_interfata()
        self.actualizeaza_sume_live()

    def construieste_interfata(self):
        # Card 1: Introducere date in procente
        card_input = tk.Frame(self, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=14)
        card_input.pack(fill="x", pady=(0, 14))

        header_card = tk.Frame(card_input, bg="#FFFFFF")
        header_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            header_card,
            text="1. Ce raporteaza fiecare sistem de securitate? (Introduceti procentele, total 100%)",
            font=("Helvetica", 11, "bold"),
            bg="#FFFFFF",
            fg="#0F172A"
        ).pack(side="left")

        ttk.Button(header_card, text="Reseteaza", style="Secondary.TButton", command=self.reseteaza).pack(side="right")
        ttk.Button(header_card, text="Simuleaza Scenariu Atac", style="Secondary.TButton", command=self.completeaza_exemplu).pack(side="right", padx=(0, 8))

        grid_frame = tk.Frame(card_input, bg="#FFFFFF")
        grid_frame.pack(fill="x")

        coloane_header = [
            ("Diagnostic / Evaluare Sistem", 42, "w"),
            ("Firewall (%)", 15, "center"),
            ("Antivirus (%)", 15, "center"),
            ("Sistem IDS (%)", 15, "center")
        ]
        for col_idx, (text_col, latime, aliniere) in enumerate(coloane_header):
            tk.Label(
                grid_frame,
                text=text_col,
                font=("Helvetica", 10, "bold"),
                bg="#F8FAFC",
                fg="#334155",
                width=latime,
                anchor=aliniere,
                pady=6,
                padx=8
            ).grid(row=0, column=col_idx, padx=3, pady=(0, 4), sticky="ew")

        for idx, sub in enumerate(self.submultimi, start=1):
            bg_rand = "#FFFFFF" if idx % 2 == 1 else "#F8FAFC"
            descriere = ETICHETE_UMANE.get(sub, str(list(sub)))
            tk.Label(
                grid_frame,
                text=descriere,
                font=("Helvetica", 10, "bold" if len(sub) == 1 else "normal"),
                bg=bg_rand,
                fg="#1E293B" if len(sub) == 1 else "#475569",
                anchor="w",
                padx=8,
                pady=4
            ).grid(row=idx, column=0, padx=3, pady=2, sticky="ew")

            for col_idx, sursa in enumerate(["Firewall", "Antivirus", "IDS"], start=1):
                var = tk.StringVar(value="0")
                var.trace_add("write", lambda *args: self.actualizeaza_sume_live())

                entry = tk.Entry(
                    grid_frame,
                    textvariable=var,
                    width=12,
                    justify="center",
                    font=("Helvetica", 10),
                    bg="#FFFFFF",
                    fg="#0F172A",
                    relief="solid",
                    bd=1
                )
                entry.grid(row=idx, column=col_idx, padx=6, pady=3, ipady=3)
                self.intrari[sursa][sub] = var

        rand_total = len(self.submultimi) + 1
        tk.Label(
            grid_frame,
            text="Total procentaj alocat (trebuie sa fie 100%):",
            font=("Helvetica", 9, "bold"),
            bg="#FFFFFF",
            fg="#64748B",
            anchor="w",
            padx=8
        ).grid(row=rand_total, column=0, pady=(6, 2), sticky="w")

        for col_idx, sursa in enumerate(["Firewall", "Antivirus", "IDS"], start=1):
            lbl = tk.Label(grid_frame, text="Total: 0%", font=("Helvetica", 9, "bold"), bg="#FFFFFF", fg="#DC2626")
            lbl.grid(row=rand_total, column=col_idx, pady=(6, 2))
            self.label_sume[sursa] = lbl

        bara_actiune = tk.Frame(card_input, bg="#FFFFFF")
        bara_actiune.pack(fill="x", pady=(10, 0))

        ttk.Button(
            bara_actiune,
            text="Analizeaza Situatia Retelei",
            style="Primary.TButton",
            command=self.calculeaza
        ).pack(side="right")

        # Card 2: Rezultat pe intelesul utilizatorului
        card_rez = tk.Frame(self, bg="#FFFFFF", highlightbackground="#E2E8F0", highlightthickness=1, padx=18, pady=14)
        card_rez.pack(fill="both", expand=True)

        top_rez = tk.Frame(card_rez, bg="#FFFFFF")
        top_rez.pack(fill="x", pady=(0, 10))

        self.banner_decizie = tk.Frame(top_rez, bg="#F1F5F9", padx=14, pady=10)
        self.banner_decizie.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.label_concluzie = tk.Label(
            self.banner_decizie,
            text="Verdict: Introduceti rapoartele sistemelor si apasati 'Analizeaza Situatia Retelei'.",
            font=("Helvetica", 11, "bold"),
            bg="#F1F5F9",
            fg="#334155"
        )
        self.label_concluzie.pack(anchor="w")

        box_acord = tk.Frame(top_rez, bg="#F8FAFC", padx=12, pady=6, highlightbackground="#E2E8F0", highlightthickness=1)
        box_acord.pack(side="right")

        self.label_acord = tk.Label(
            box_acord,
            text="Consens intre sisteme: -",
            font=("Helvetica", 9, "bold"),
            bg="#F8FAFC",
            fg="#475569"
        )
        self.label_acord.pack(anchor="w")

        self.bara_acord = ttk.Progressbar(box_acord, length=190, mode="determinate", maximum=100)
        self.bara_acord.pack(pady=(4, 0))

        # Tabel simplificat cu concluzii clare pe cele 3 stari principale
        coloane = ("scenariu", "minim", "maxim", "incertitudine", "recomandare")
        self.tabel = ttk.Treeview(card_rez, columns=coloane, show="headings", style="Modern.Treeview", height=5)
        self.tabel.heading("scenariu", text="Scenariu Evaluat")
        self.tabel.heading("minim", text="Siguranta Confirmata")
        self.tabel.heading("maxim", text="Probabilitate Maxima")
        self.tabel.heading("incertitudine", text="Marja de Incertitudine")
        self.tabel.heading("recomandare", text="Interpretare")

        self.tabel.column("scenariu", width=220, anchor="w")
        self.tabel.column("minim", width=155, anchor="center")
        self.tabel.column("maxim", width=155, anchor="center")
        self.tabel.column("incertitudine", width=165, anchor="center")
        self.tabel.column("recomandare", width=230, anchor="w")

        self.tabel.tag_configure("par", background="#F8FAFC")
        self.tabel.tag_configure("impar", background="#FFFFFF")
        self.tabel.pack(fill="both", expand=True)

    def actualizeaza_sume_live(self):
        for sursa, lbl in self.label_sume.items():
            total = 0.0
            eroare = False
            for var in self.intrari[sursa].values():
                txt = var.get().strip()
                if txt == "":
                    continue
                try:
                    total += float(txt)
                except ValueError:
                    eroare = True
                    break

            if eroare:
                lbl.config(text="Valoare invalida", fg="#DC2626")
            elif round(total, 2) == 100.0:
                lbl.config(text=f"Total: {total:.0f}%  OK", fg="#16A34A")
            else:
                lbl.config(text=f"Total: {total:.0f}% (necesar 100%)", fg="#D97706")

    def completeaza_exemplu(self):
        self.reseteaza()
        exemplu = {
            "Firewall": {
                frozenset(["IntruziuneRetea"]): "50",
                frozenset(["Normal", "IntruziuneRetea"]): "30",
                frozenset(["Normal", "Malware", "IntruziuneRetea"]): "20"
            },
            "Antivirus": {
                frozenset(["Normal", "IntruziuneRetea"]): "70",
                frozenset(["Normal"]): "10",
                frozenset(["Normal", "Malware", "IntruziuneRetea"]): "20"
            },
            "IDS": {
                frozenset(["IntruziuneRetea"]): "60",
                frozenset(["Malware", "IntruziuneRetea"]): "20",
                frozenset(["Normal", "Malware", "IntruziuneRetea"]): "20"
            }
        }
        for sursa, valori in exemplu.items():
            for sub, val in valori.items():
                self.intrari[sursa][sub].set(val)

    def reseteaza(self):
        for sursa in self.intrari:
            for sub in self.intrari[sursa]:
                self.intrari[sursa][sub].set("0")

    def calculeaza(self):
        try:
            surse = {}
            for nume in ["Firewall", "Antivirus", "IDS"]:
                mase = {}
                for sub, var in self.intrari[nume].items():
                    procent = float(var.get().strip() or 0.0)
                    if procent != 0:
                        mase[sub] = round(procent / 100.0, 6)
                surse[nume] = DempsterShafer(self.theta, mase)

            rezultat, conflicte = surse["Firewall"].combina_multiple([surse["Antivirus"], surse["IDS"]])
            self.afiseaza_rezultate(rezultat, conflicte)

        except ValueError as e:
            messagebox.showwarning("Verificati procentele", f"Datele introduse nu sunt valide:\n{e}\n(Asigurati-va ca totalul pe fiecare coloana este 100%)")
        except ZeroDivisionError:
            messagebox.showerror("Contradictie totala", "Sistemele se contrazic 100% intre ele si nu se poate lua o decizie automata.")

    def afiseaza_rezultate(self, rezultat, conflicte):
        for rand in self.tabel.get_children():
            self.tabel.delete(rand)

        # Afisam pe intelesul utilizatorului cele 3 stari reale
        for idx, stare in enumerate(self.theta):
            siguranta = rezultat.bel([stare]) * 100
            maxim = rezultat.pl([stare]) * 100
            incert = max(0.0, maxim - siguranta)

            if siguranta >= 60:
                status = "Risc ridicat — Necesita actiune" if stare != "Normal" else "Sistem in siguranta"
            elif maxim >= 30:
                status = "Posibil — Necesita monitorizare"
            else:
                status = "Foarte putin probabil"

            tag = "par" if idx % 2 == 0 else "impar"
            self.tabel.insert("", tk.END, tags=(tag,), values=(
                NUME_SCURTE[stare],
                f"{siguranta:.1f}%",
                f"{maxim:.1f}%",
                f"± {incert:.1f}%",
                status
            ))

        # Consensul intre surse = 100% - conflictul maxim
        conflict_max = max(conflicte) if conflicte else 0.0
        consens = max(0.0, (1.0 - conflict_max) * 100)
        self.label_acord.config(text=f"Consens intre sisteme: {consens:.1f}%")
        self.bara_acord["value"] = consens

        castigator = max(self.theta, key=lambda ip: (rezultat.bel([ip]), rezultat.pl([ip])))
        bel_pct = rezultat.bel([castigator]) * 100
        pl_pct = rezultat.pl([castigator]) * 100

        if castigator == "Normal":
            bg_alert, fg_alert = "#DCFCE7", "#166534"
            mesaj = f"VERDICT: Trafic Normal (Siguranta confirmata: {bel_pct:.1f}%, probabilitate pana la {pl_pct:.1f}%)"
        else:
            bg_alert, fg_alert = "#FEE2E2", "#991B1B"
            mesaj = f"ALERTA: {NUME_SCURTE[castigator]} (Confirmat: {bel_pct:.1f}%, probabilitate maxima: {pl_pct:.1f}%)"

        self.banner_decizie.config(bg=bg_alert)
        self.label_concluzie.config(text=mesaj, bg=bg_alert, fg=fg_alert)