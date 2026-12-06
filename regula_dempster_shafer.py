from itertools import chain, combinations

class DempsterShafer:

    def __init__(self, theta, mase = None):
        self.theta = frozenset(theta)   # cadrul de discernamant (toate variantele posibile)
        self.mase = {}

        # calcul masa pentru fiecare submultime a lui theta
        if mase is not None:
            for ipoteza, valoare in mase.items():
                fs = frozenset(ipoteza)
                if fs in self.mase:
                    self.mase[fs] = self.mase[fs] + valoare
                else:
                    self.mase[fs] = 0.0 + valoare
            self.validare_mase()

    # functie luata de pe
    # https://stackoverflow.com/questions/7988695/getting-the-subsets-of-a-set-in-python
    def genereaza_submultimi(self):
        elemente = list(self.theta)
        submultimi = chain.from_iterable(combinations(elemente, r) for r in range(len(elemente) + 1))
        return [frozenset(s) for s in submultimi]

    def validare_mase(self):
        for ipoteza, valoare in self.mase.items():
            # daca nu e o submultime a lui theta
            if not ipoteza.issubset(self.theta):
                raise ValueError(f"Ipoteza {set(ipoteza)} nu e o submultime valida!")

            # m(multimea vida) = 0
            if len(ipoteza) == 0 and valoare != 0:
                raise ValueError("Masa multimii vida trebuie sa fie 0");

            # m(submultime) > 0
            if valoare < 0:
                raise ValueError(f"Masa submultimii {set(ipoteza)} trebuie sa fie pozitiva sau nula!")

        # dupa ce am verificat ca fiecare regula de baza este respectata
        # calculam suma maselor care trebuie sa fie egala cu 1
        suma = sum(self.mase.values())
        if round(suma, 6) != 1:
            raise ValueError(f"Suma maselor trebuie sa fie 1! (suma actuala = {suma:.4f})")

        return True

    def combina(self, sursa):
        if self.theta != sursa.theta:
            raise ValueError("Sursele trebuie sa aiba acelasi cadru de discernamant")

        mase_nenormalizate = {}
        conflict_k = 0.0

        for B, val1 in self.mase.items():
            for C, val2 in sursa.mase.items():
                intersectie = B & C
                produs = val1 * val2

                if len(intersectie) == 0:
                    conflict_k += produs
                else:
                    mase_nenormalizate[intersectie] = mase_nenormalizate.get(intersectie, 0.0) + produs

        if conflict_k == 1:
            raise ZeroDivisionError("Conflict total!")

        factor_normalizare = 1 - conflict_k
        mase_combinate = {
            ipoteza: val / factor_normalizare
            for ipoteza, val in mase_nenormalizate.items()
            if val > 0
        }

        rezultat = DempsterShafer(self.theta, mase_combinate)
        return rezultat, conflict_k

    def combina_multiple(self, lista_surse):
        if not lista_surse:
            raise ValueError("Lista de surse este vida!")

        curent = self
        conflicte = []

        for urmatoarea_sursa in lista_surse:
            curent, k = curent.combina(urmatoarea_sursa)
            conflicte.append(k)

        return curent, conflicte

    # functia de credinta
    # bel(A) = suma maselor submultimilor B din A
    def bel(self, ipoteza):
        A = frozenset(ipoteza)
        suma = 0

        for B, valoare in self.mase.items():
            if len(B) > 0 and B.issubset(A):
                suma = suma + valoare

        return suma

    # functia de plauzibilitate
    # pl(A) = 1 - bel(A negat)
    def pl(self, ipoteza):
        A = frozenset(ipoteza)
        A_negat = self.theta - A
        suma = 1.0 - self.bel(A_negat)

        return suma
