#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Podstawy Sztucznej Inteligencji (PSI) - Ćwiczenia 4
Problem N-hetmanów rozwiązywany za pomocą Algorytmu Genetycznego

Autor: Konrad Dobroś
Prowadzący: dr inż. Konrad Kosmatka (Politechnika Warszawska)
"""

import sys
import random
import time


# =====================================================================
# 1. FUNKCJA OCENY PRZYSTOSOWANIA (FITNESS FUNCTION / LICZENIE BŁĘDÓW)
# =====================================================================
def oblicz_blad(osobnik):
    """
    Funkcja oceny: liczy ile par hetmanów wzajemnie się atakuje.
    Im MNIEJSZY błąd, tym LEPSZY osobnik.
    Cel algorytmu to błąd równy 0 (brak jakichkolwiek kolizji).

    Reprezentacja osobnika:
    Osobnik to zwykła lista liczb całkowitych o długości N.
    - Indeks w liście oznacza numer wiersza (od 0 do N-1).
    - Wartość pod tym indeksem oznacza numer kolumny (od 0 do N-1).
    Przykład dla N=4: [1, 3, 0, 2] oznacza:
      - wiersz 0 -> hetman w kolumnie 1
      - wiersz 1 -> hetman w kolumnie 3
      - wiersz 2 -> hetman w kolumnie 0
      - wiersz 3 -> hetman w kolumnie 2

    Dzięki temu, że każdy hetman ma swój unikalny wiersz (indeks),
    hetmany NIGDY nie znajdą się w tym samym wierszu!
    Musimy więc sprawdzić tylko dwa warunki ataku:
      1. Czy są w tej samej kolumnie?
      2. Czy są na tej samej przekątnej?
    """
    blad = 0
    n = len(osobnik)

    # Sprawdzamy każdą parę hetmanów (hetman 'i' oraz hetman 'j')
    for i in range(n):
        for j in range(i + 1, n):
            # 1. Kolizja w kolumnie:
            # Dwa hetmany stoją w tej samej kolumnie, gdy ich wartości są równe.
            if osobnik[i] == osobnik[j]:
                blad += 2  # +2 punkty błędu (hetman 'i' atakuje 'j', a 'j' atakuje 'i')

            # 2. Kolizja po przekątnej:
            # Na szachownicy dwa pola leżą na tej samej przekątnej wtedy i tylko wtedy,
            # gdy odległość w pionie |i - j| jest równa odległości w poziomie |kol_i - kol_j|.
            elif abs(osobnik[i] - osobnik[j]) == abs(i - j):
                blad += 2  # +2 punkty błędu (wzajemny atak po skosie)

    return blad


# =====================================================================
# 2. RYSOWANIE SZACHOWNICY W KONSOLI (FORMAT IDENTYCZNY Z PROWADZĄCYM)
# =====================================================================
def wypisz_szachownice(osobnik):
    """
    Rysuje czytelną szachownicę w terminalu:
    - Kolumny oznaczone są literami: A, B, C, D...
    - Wiersze numerowane są od 1 do N.
    - Pole z hetmanem to litera 'X'.
    - Puste pole to kropka '.'.
    """
    n = len(osobnik)
    litery = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # Przygotowujemy nagłówek liter kolumn (np. ABCD lub ABCDEFGH)
    if n <= 26:
        naglowek = litery[:n]
    else:
        naglowek = " ".join(f"{i:02d}" for i in range(n))

    print(f"   {naglowek}")

    # Rysujemy wiersz po wierszu
    for wiersz in range(n):
        kolumna_hetmana = osobnik[wiersz]
        # Tworzymy kropki dla pustych pól i 'X' na pozycji hetmana
        linia = "".join("X" if kol == kolumna_hetmana else "." for kol in range(n))
        # f"{wiersz + 1:>2}" ładnie wyrównuje numery wierszy do prawej
        print(f"{wiersz + 1:>2} {linia}")


# =====================================================================
# 3. GŁÓWNA PĘTLA ALGORYTMU GENETYCZNEGO
# =====================================================================
def algorytm_genetyczny(
    n=8,
    rozmiar_populacji=100,
    limit_iteracji=10000,
    procent_krzyzowania=0.8,
    procent_mutacji=0.4,
):
    """
    Implementacja krok po kroku zgodna z instrukcją do laboratorium 4:

    1. Ustalenie parametrów (populacja, limit iteracji, prawdopodobieństwa).
    2. Inicjalizacja populacji losowych konfiguracji.
    3. Pętla pokoleń:
       - Sprawdzenie czy mamy osobnika z błędem 0 (sukces!).
       - Krzyżowanie jednopunktowe (crossover) - łączenie cech dwojga rodziców.
       - Mutacja (mutation) - losowa zmiana kolumny wybranego hetmana.
       - Selekcja (selection) - połączenie starych i nowych osobników,
         posortowanie według błędu i zachowanie najlepszych N osobników.
    """
    print(f"N = {n}")

    # Matematyczny fakt: dla planszy 2x2 oraz 3x3 nie da się ustawić hetmanów bez kolizji
    if n in (2, 3):
        print(f"UWAGA: Dla N = {n} nie ma żadnych rozwiązań matematycznych!")

    # -----------------------------------------------------------------
    # KROK 1: Inicjalizacja losowej populacji
    # -----------------------------------------------------------------
    # Każdy osobnik to lista losowych liczb z przedziału [0, N-1].
    # Przechowujemy parę: [obliczony_błąd, lista_pozycji],
    # dzięki czemu nie musimy liczyć błędu wielokrotnie dla tego samego osobnika.
    populacja = []
    for _ in range(rozmiar_populacji):
        losowy_osobnik = [random.randint(0, n - 1) for _ in range(n)]
        blad = oblicz_blad(losowy_osobnik)
        populacja.append([blad, losowy_osobnik])

    # Sortujemy populację od najmniejszego błędu (najlepsi na początku)
    populacja.sort(key=lambda x: x[0])

    # Zmienne do monitorowania postępu
    czas_start = time.time()
    poprzedni_min_blad = populacja[0][0]
    iteracje_bez_poprawy = 0

    # -----------------------------------------------------------------
    # KROK 2: Główna pętla ewolucji (kolejne pokolenia / iteracje)
    # -----------------------------------------------------------------
    for iteracja in range(1, limit_iteracji + 1):
        # Najlepszy osobnik znajduje się zawsze na indeksie 0
        min_blad, najlepszy_osobnik = populacja[0]

        # Wypisujemy aktualny stan (dokładnie tak jak w przykładzie prowadzącego)
        print(f"Iteracja: {iteracja}. Minimalny błąd: {min_blad}")

        # WARUNEK STOPU: Jeśli znaleźliśmy osobnika z błędem 0, to jest to idealne rozwiązanie!
        if min_blad == 0:
            czas_trwania = time.time() - czas_start
            print(f"Iteracja: {iteracja} - odnaleziono ustawienie!")
            lista_str = ", ".join(str(k) for k in najlepszy_osobnik)
            print(f"Lista: {lista_str}\n")
            wypisz_szachownice(najlepszy_osobnik)
            print(
                f"\nZnaleziono bezbłędne rozwiązanie w {iteracja} iteracjach (czas: {czas_trwania:.3f} s)."
            )
            return True

        # Mechanizm zapobiegający utknięciu w tzw. "lokalnym minimum":
        # Jeśli przez 50 iteracji błąd w ogóle nie spadł, to znaczy, że osobniki w populacji
        # stały się zbyt do siebie podobne. Wtedy najsłabszą połowę zastępujemy
        # nowymi, świeżymi losowymi osobnikami (tzw. imigracja / świeża krew).
        if min_blad < poprzedni_min_blad:
            poprzedni_min_blad = min_blad
            iteracje_bez_poprawy = 0
        else:
            iteracje_bez_poprawy += 1

        if iteracje_bez_poprawy >= 50:
            polowa = rozmiar_populacji // 2
            for idx in range(polowa, rozmiar_populacji):
                nowy_losowy = [random.randint(0, n - 1) for _ in range(n)]
                populacja[idx] = [oblicz_blad(nowy_losowy), nowy_losowy]
            iteracje_bez_poprawy = 0

        # Tworzymy nowe pokolenie
        nowe_osobniki = []

        # -------------------------------------------------------------
        # A. KRZYŻOWANIE (Crossover)
        # -------------------------------------------------------------
        # Losujemy dwie konfiguracje z populacji i wymieniamy się ich fragmentami
        liczba_krzyzowan = int(rozmiar_populacji * procent_krzyzowania / 2)
        for _ in range(liczba_krzyzowan):
            # Losujemy dwóch rodziców (z obecnej populacji)
            rodzic1 = random.choice(populacja)[1]
            rodzic2 = random.choice(populacja)[1]

            # Losujemy pozycję łamania wektora (punkt podziału) od 1 do n-1
            punkt = random.randint(1, n - 1)

            # Tworzymy parę dzieci ze skrzyżowanych fragmentów rodziców:
            dziecko1 = rodzic1[:punkt] + rodzic2[punkt:]
            dziecko2 = rodzic2[:punkt] + rodzic1[punkt:]

            # Oceniamy błąd dzieci i dodajemy je do puli
            nowe_osobniki.append([oblicz_blad(dziecko1), dziecko1])
            nowe_osobniki.append([oblicz_blad(dziecko2), dziecko2])

        # -------------------------------------------------------------
        # B. MUTACJA (Mutation)
        # -------------------------------------------------------------
        # Losujemy osobnika, wybieramy jeden losowy wiersz i przestawiamy w nim hetmana
        liczba_mutacji = int(rozmiar_populacji * procent_mutacji)
        for _ in range(liczba_mutacji):
            rodzic = random.choice(populacja)[1]
            zmutowany = list(rodzic)  # robimy kopię, aby nie psuć oryginału

            # Losujemy indeks wiersza i zamieniamy kolumnę na losową z przedziału [0, n - 1]
            losowy_wiersz = random.randint(0, n - 1)
            zmutowany[losowy_wiersz] = random.randint(0, n - 1)

            # Oceniamy błąd i dodajemy do puli
            nowe_osobniki.append([oblicz_blad(zmutowany), zmutowany])

        # -------------------------------------------------------------
        # C. SELEKCJA (Selection)
        # -------------------------------------------------------------
        # 1. Łączymy dotychczasową populację z nowo powstałymi dziećmi i zmutowanymi
        populacja.extend(nowe_osobniki)

        # 2. Sortujemy całą połączoną populację rosnąco według błędu (od 0 wzwyż)
        populacja.sort(key=lambda x: x[0])

        # 3. Zachowujemy tylko 'rozmiar_populacji' najlepszych osobników (obcinamy nadmiar)
        populacja = populacja[:rozmiar_populacji]

    # Jeśli skończyły się iteracje i nie znaleziono błędu 0:
    print("Wyczerpano limit iteracji…")
    return False


# =====================================================================
# 4. GŁÓWNY PUNKT WEJŚCIA PROGRAMU
# =====================================================================
def main():
    """
    Pozwala uruchomić program:
      - Z argumentem z wiersza poleceń, np.: python3 program.py 8
      - Lub interaktywnie, pytając użytkownika o liczbę N.
    """
    print("=" * 60)
    print("  Problem N-hetmanów - Algorytm Genetyczny (Lab 4 PSI)")
    print("=" * 60)

    # 1. Sprawdzamy czy podano argument w terminalu (np. python3 program.py 8)
    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
        except ValueError:
            print(f"Błędny argument: '{sys.argv[1]}'. Podaj liczbę całkowitą.")
            sys.exit(1)
    else:
        # 2. Jeśli nie podano argumentu, pytamy użytkownika w konsoli
        try:
            wpis = input("Podaj liczbę hetmanów N (domyślnie 8, wciśnij Enter): ").strip()
            if wpis == "":
                n = 8
            else:
                n = int(wpis)
        except (ValueError, EOFError, KeyboardInterrupt):
            n = 8

    if n < 1:
        print("Liczba hetmanów N musi być większa od 0.")
        sys.exit(1)

    print()
    algorytm_genetyczny(
        n=n,
        rozmiar_populacji=100,
        limit_iteracji=10000,
        procent_krzyzowania=0.8,
        procent_mutacji=0.4,
    )


if __name__ == "__main__":
    main()
