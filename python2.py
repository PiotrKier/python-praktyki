import os

priorytet = []
działa = 1
plik = "tasks.txt"

def save_tasks():
    with open(plik, "w", encoding="utf-8") as f:
        for tytul, pri, status in priorytet:
            f.write(f"{tytul}|{pri}|{status}\n")
    print("Zapisano zadania do pliku.")

def load_tasks():
    if not os.path.exists(plik):
        return

    with open(plik, "r", encoding="utf-8") as f:
        for linia in f:
            linia = linia.strip()
            if linia == "":
                continue
            tytul, pri, status = linia.split("|")
            priorytet.append([tytul, pri, status])
    print("Wczytano zadania z pliku.")

def dodawanie():
    print("Podaj tytuł zadania: ")
    tytul = input()
    print("Podaj priorytet zadania (wysoki/sredni/niski): ")
    pri = input()
    lista = [tytul, pri, ""]
    priorytet.append(lista)
    print(f"Dodano zadanie '{tytul}' o priorytecie '{pri}'.")

def pokaz_zadania():
    if len(priorytet) == 0:
        print("Brak zadań.")
        return
    for index, zad in enumerate(priorytet):
        status = zad[2] if zad[2] else "Nie"
        print(f"{index}. Tytuł: {zad[0]}, Priorytet: {zad[1]}, Zrobione: {status}")

def czy_zrobione():
    pokaz_zadania()
    if len(priorytet) == 0:
        return
    print("Podaj numer zadania, które chcesz oznaczyć jako zrobione:")
    try:
        nr = int(input())
    except ValueError:
        print("To nie jest poprawny numer.")
        return

    if 0 <= nr < len(priorytet):
        priorytet[nr][2] = "Tak"
        print(f"Zadanie '{priorytet[nr][0]}' oznaczono jako zrobione.")
    else:
        print("Nie ma takiego numeru!")

def usun_zadanie():
    pokaz_zadania()
    if len(priorytet) == 0:
        return
    print("Podaj numer zadania, które chcesz usunąć:")
    try:
        nr = int(input())
    except ValueError:
        print("To nie jest poprawny numer.")
        return

    if 0 <= nr < len(priorytet):
        usuniete = priorytet.pop(nr)
        print(f"Usunięto zadanie: '{usuniete[0]}'")
    else:
        print("Nie ma takiego numeru!")

load_tasks()

while działa == 1:
    print("\nCo chcesz zrobić")
    print("1. Dodaj zadanie")
    print("2. Pokaż zadania")
    print("3. Zmień status na zrobione")
    print("4. Usuń zadanie")
    print("5. Zapisz zadania do pliku")
    print("6. Wczytaj zadania z pliku")
    print("7. Zakończ program")

    try:
        x = int(input())
    except ValueError:
        print("Wpisz numer opcji.")
        continue

    if x == 1:
        dodawanie()
    elif x == 2:
        pokaz_zadania()
    elif x == 3:
        czy_zrobione()
    elif x == 4:
        usun_zadanie()
    elif x == 5:
        save_tasks()
    elif x == 6:
        priorytet.clear()
        load_tasks()
    elif x == 7:
        działa = 0
    else:
        print("Wpisałeś zły numer")