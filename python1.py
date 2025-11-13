# Zadanie 1
rok_urodzenia = int(input("Podaj rok urodzenia: "))
obecny_rok = 2025
wiek = obecny_rok - rok_urodzenia

if wiek >= 18:
    print("Jesteś pełnoletni.")
else:
    print("Jesteś niepełnoletni.")

# Zadanie 2
kilometry = float(input("Ile kilometrów chcesz przejechać? "))
spalanie = float(input("Podaj średnie spalanie auta (l/100 km): "))
cena_paliwa = float(input("Podaj cenę paliwa za litr: "))

litry = (kilometry / 100) * spalanie
koszt = litry * cena_paliwa

pasażerowie = int(input("Podaj liczbę pasażerów (łącznie z Tobą): "))
koszt_na_osobe = koszt / pasażerowie

print(f"\nZużyjesz {litry:.2f} litrów paliwa.")
print(f"Koszt podróży: {koszt:.2f} zł.")
print(f"Koszt na osobę: {koszt_na_osobe:.2f} zł.")

if kilometry > 500:
    print("Długa trasa – zaplanuj przerwy na odpoczynek!")

# Zadanie 3
wyniki = (45, 67, 82, 90, 55, 74, 100, 61)

srednia = sum(wyniki) / len(wyniki)
print(f"Średnia ocen: {srednia:.2f}")

print("Wyniki powyżej średniej:")
for w in wyniki:
    if w > srednia:
        print(w)

zdali = sum(1 for w in wyniki if w >= 60)
print(f"Liczba osób, które zdały test: {zdali}")

if 100 in wyniki:
    print("Gratulacje dla najlepszego uczestnika!")

# Zadanie 4
produkty = ("mleko", "chleb", "masło", "ser", "jabłka", "banany", "ryż", "makaron", "kawa", "herbata")

koszyk = []

for i in range(3):
    produkt = input(f"Podaj nazwę produktu nr {i+1}: ").lower()
    if produkt in produkty:
        koszyk.append(produkt)
    else:
        print(f"Produkt '{produkt}' jest niedostępny.")

print("\nTwój koszyk (alfabetycznie):")
for p in sorted(koszyk):
    print(p)

# Zadanie 5
def analizuj_tekst(tekst):
    tekst_sformatowany = tekst.strip().lower().replace("python", "PYTHON")

    slowa = tekst_sformatowany.split()
    tekst_odwrocony = " ".join(slowo[::-1] for slowo in slowa)

    licznik_liter = {}
    for znak in tekst_sformatowany:
        if znak.isalpha():
            licznik_liter[znak] = licznik_liter.get(znak, 0) + 1

    return {
        "tekst_sformatowany": tekst_sformatowany,
        "tekst_odwrocony": tekst_odwrocony,
        "licznik_liter": licznik_liter
    }

tekst = input("Podaj tekst: ")
wynik = analizuj_tekst(tekst)

print("\n=== Wynik analizy ===")
print("Sformatowany tekst:", wynik["tekst_sformatowany"])
print("Odwrócony tekst:", wynik["tekst_odwrocony"])
print("Licznik liter:", wynik["licznik_liter"])

# Zadanie 6
def student_info():
    imie = input("Podaj imię: ")
    nazwisko = input("Podaj nazwisko: ")
    rok = input("Podaj rok studiów: ")
    kierunek = input("Podaj kierunek studiów: ")

    oceny = input("Podaj oceny (oddzielone spacją): ")
    oceny = [float(o) for o in oceny.split()]
    srednia = sum(oceny) / len(oceny)

    a = float(input("Podaj długość boku a prostokąta: "))
    b = float(input("Podaj długość boku b prostokąta: "))
    pole = a * b
    obwod = 2 * (a + b)

    student = {
        "imie": imie,
        "nazwisko": nazwisko,
        "rok": rok,
        "kierunek": kierunek,
        "oceny": oceny,
        "srednia": srednia,
        "pole_prostokata": pole,
        "obwod_prostokata": obwod
    }

    return student

raport = student_info()

print("\n=== Raport studenta ===")
for klucz, wartosc in raport.items():
    print(f"{klucz}: {wartosc}")
    