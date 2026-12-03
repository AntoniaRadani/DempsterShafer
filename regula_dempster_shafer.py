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

    def genereaza_submultimi(self):
        pass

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
        if suma != 1:
            raise ValueError(f"Suma maselor trebuie sa fie 1! (suma actuala = {suma:.4f})")

        return True

    def combina(self):
        pass

    def combina_multiple(self):
        pass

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
