import tkinter as tk
from tkinter import ttk
from tab_securitate import TabSecuritate
from tab_senzori import TabSenzori


class AplicatieDempsterShafer:
    def __init__(self, root):
        self.root = root
        self.root.title("SentinelAI — Asistent Inteligent de Decizie")
        self.root.geometry("1040x760")
        self.root.minsize(960, 700)
        self.root.configure(bg="#F1F5F9")

        self.configureaza_stiluri()
        self.construieste_header()

        self.container = tk.Frame(self.root, bg="#F1F5F9")
        self.container.pack(fill="both", expand=True, padx=20, pady=(15, 20))

        self.tab_securitate = TabSecuritate(self.container)
        self.tab_senzori = TabSenzori(self.container)

        self.activeaza_tab("securitate")

    def configureaza_stiluri(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background="#F1F5F9")

        style.configure(
            "Primary.TButton",
            font=("Helvetica", 10, "bold"),
            background="#2563EB",
            foreground="#FFFFFF",
            borderwidth=0,
            padding=(16, 9)
        )
        style.map("Primary.TButton", background=[("active", "#1D4ED8")])

        style.configure(
            "Secondary.TButton",
            font=("Helvetica", 10),
            background="#E2E8F0",
            foreground="#1E293B",
            borderwidth=0,
            padding=(12, 8)
        )
        style.map("Secondary.TButton", background=[("active", "#CBD5E1")])

        style.configure(
            "Modern.Treeview",
            background="#FFFFFF",
            foreground="#1E293B",
            rowheight=30,
            fieldbackground="#FFFFFF",
            borderwidth=0,
            font=("Helvetica", 10)
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#F8FAFC",
            foreground="#475569",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padding=(6, 6)
        )
        style.map("Modern.Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1E3A8A")])

    def construieste_header(self):
        header = tk.Frame(self.root, bg="#0F172A", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        inner = tk.Frame(header, bg="#0F172A")
        inner.pack(fill="both", expand=True, padx=24, pady=14)

        stanga = tk.Frame(inner, bg="#0F172A")
        stanga.pack(side="left", fill="y")

        tk.Label(
            stanga,
            text="SENTINEL AI — ANALIZA SI DECIZIE MULTI-SURSA",
            font=("Helvetica", 15, "bold"),
            bg="#0F172A",
            fg="#F8FAFC"
        ).pack(anchor="w")

        tk.Label(
            stanga,
            text="Evaluare automata a riscurilor prin combinarea rapoartelor din mai multe surse",
            font=("Helvetica", 10),
            bg="#0F172A",
            fg="#94A3B8"
        ).pack(anchor="w", pady=(2, 0))

        dreapta = tk.Frame(inner, bg="#1E293B", padx=4, pady=4)
        dreapta.pack(side="right", pady=4)

        self.btn_sec = tk.Button(
            dreapta,
            text="  Monitorizare Retea  ",
            font=("Helvetica", 10, "bold"),
            bd=0,
            cursor="hand2",
            pady=6,
            command=lambda: self.activeaza_tab("securitate")
        )
        self.btn_sec.pack(side="left", padx=(0, 4))

        self.btn_senz = tk.Button(
            dreapta,
            text="  Asistent Senzori Auto  ",
            font=("Helvetica", 10, "bold"),
            bd=0,
            cursor="hand2",
            pady=6,
            command=lambda: self.activeaza_tab("senzori")
        )
        self.btn_senz.pack(side="left")

    def activeaza_tab(self, nume_tab):
        if nume_tab == "securitate":
            self.tab_senzori.pack_forget()
            self.tab_securitate.pack(fill="both", expand=True)
            self.btn_sec.configure(bg="#2563EB", fg="#FFFFFF")
            self.btn_senz.configure(bg="#1E293B", fg="#94A3B8")
        else:
            self.tab_securitate.pack_forget()
            self.tab_senzori.pack(fill="both", expand=True)
            self.btn_senz.configure(bg="#2563EB", fg="#FFFFFF")
            self.btn_sec.configure(bg="#1E293B", fg="#94A3B8")