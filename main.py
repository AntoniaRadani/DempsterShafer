from regula_dempster_shafer import DempsterShafer


def main():
    theta = ["A", "B", "C"]

    print("--- Test 1: Submultimile lui Theta ---")
    ds = DempsterShafer(theta)
    submultimi = ds.genereaza_submultimi()
    # afisam doar submultimile nevide
    lista_afisare = []
    for s in submultimi:
        if len(s) > 0:
            lista_afisare.append(set(s))
    print("Submultimi:", lista_afisare)
    print()

    print("--- Test 2: Combinare 2 surse fara conflict (K = 0) ---")
    m1 = DempsterShafer(theta, {
        ("A", "B"): 0.6,
        ("A", "B", "C"): 0.4
    })
    m2 = DempsterShafer(theta, {
        ("B",): 0.7,
        ("A", "B", "C"): 0.3
    })

    rezultat12, k12 = m1.combina(m2)
    print("Conflict K =", round(k12, 4))
    for ipoteza, valoare in rezultat12.mase.items():
        print("  m(", set(ipoteza), ") =", round(valoare, 4))
    print("Bel({B}) =", round(rezultat12.bel(["B"]), 4))
    print("Pl({B})  =", round(rezultat12.pl(["B"]), 4))
    print()

    print("--- Test 3: Combinare 3 surse cu conflict ---")
    s1 = DempsterShafer(theta, {("A",): 0.5, ("A", "B"): 0.3, ("A", "B", "C"): 0.2})
    s2 = DempsterShafer(theta, {("A", "B"): 0.6, ("C",): 0.2, ("A", "B", "C"): 0.2})
    s3 = DempsterShafer(theta, {("A",): 0.4, ("B", "C"): 0.4, ("A", "B", "C"): 0.2})

    rezultat_final, conflicte = s1.combina_multiple([s2, s3])
    print("Conflicte K pe etape:", [round(k, 4) for k in conflicte])
    for elem in theta:
        b = rezultat_final.bel([elem])
        p = rezultat_final.pl([elem])
        print(f"Ipoteza {elem}: Bel = {round(b, 4)}, Pl = {round(p, 4)}, Incertitudine = {round(p - b, 4)}")
    print()

    print("--- Test 4: Sursa cu ignoranta totala m(Theta) = 1 ---")
    s_ignoranta = DempsterShafer(theta, {("A", "B", "C"): 1.0})
    rez_neutru, k_neutru = m2.combina(s_ignoranta)
    print("Conflict K =", round(k_neutru, 4))
    for ipoteza, valoare in rez_neutru.mase.items():
        print("  m(", set(ipoteza), ") =", round(valoare, 4))
    print()

    print("--- Test 5: Conflict mare (Paradoxul lui Zadeh) ---")
    z1 = DempsterShafer(theta, {("A",): 0.9, ("B",): 0.1})
    z2 = DempsterShafer(theta, {("C",): 0.9, ("B",): 0.1})
    rez_zadeh, k_zadeh = z1.combina(z2)
    print("Conflict K =", round(k_zadeh, 4))
    for ipoteza, valoare in rez_zadeh.mase.items():
        print("  m(", set(ipoteza), ") =", round(valoare, 4))
    print()

    print("--- Test 6: Verificare erori / validari ---")

    # 1. Suma maselor != 1
    try:
        DempsterShafer(theta, {("A",): 0.4, ("B",): 0.4})
    except ValueError as e:
        print("OK (suma != 1):", e)

    # 2. Masa negativa
    try:
        DempsterShafer(theta, {("A",): -0.1, ("B",): 1.1})
    except ValueError as e:
        print("OK (masa negativa):", e)

    # 3. Element care nu exista in Theta
    try:
        DempsterShafer(theta, {("D",): 1.0})
    except ValueError as e:
        print("OK (ipoteza invalida):", e)

    # 4. Masa multimii vide != 0
    try:
        DempsterShafer(theta, {(): 0.2, ("A",): 0.8})
    except ValueError as e:
        print("OK (multime vida):", e)

    # 5. Cadre Theta diferite
    try:
        alta_sursa = DempsterShafer(["X", "Y"], {("X",): 1.0})
        m1.combina(alta_sursa)
    except ValueError as e:
        print("OK (theta diferit):", e)

    # 6. Lista de surse vida
    try:
        m1.combina_multiple([])
    except ValueError as e:
        print("OK (lista vida):", e)

    # 7. Conflict total K = 1
    try:
        s_a = DempsterShafer(theta, {("A",): 1.0})
        s_b = DempsterShafer(theta, {("B",): 1.0})
        s_a.combina(s_b)
    except ZeroDivisionError as e:
        print("OK (conflict total):", e)


if __name__ == "__main__":
    main()