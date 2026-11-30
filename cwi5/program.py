#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
Podstawy Sztucznej Inteligencji (PSI) - Ćwiczenia 5
Temat: Gra Kółko i Krzyżyk z rekurencyjnym algorytmem Minimax i ograniczeniem głębokości

Autor: Konrad Dobroś
Prowadzący: mgr Konrad Kosmatka (Politechnika Warszawska)
=============================================================================
"""

import sys

# Stała oznaczająca wolne (niezajęte) pole na planszy
PUSTE = " "


# =====================================================================
# KROK 1: WYŚWIETLANIE PLANSZY W KONSOLI
# =====================================================================
def rysuj_plansze(plansza):
    """
    Rysuje aktualny stan planszy w czytelny sposób w terminalu.
    
    Aby ułatwić człowiekowi wybór ruchu:
    - jeśli pole jest wolne (spacja), wypisujemy jego numer (od 1 do N*N),
    - jeśli pole jest już zajęte, wypisujemy wstawiony znak ('X' lub 'O').
    """
    n = len(plansza)                      # Rozmiar boku planszy (np. 3 dla planszy 3x3)
    szer = len(str(n * n))                # Szerokość tekstu dla największego numeru (np. 1 dla 9, 2 dla 16)
    linia = "+".join(["-" * (szer + 2)] * n)  # Pozioma kreska oddzielająca wiersze (np. "---+---+---")

    print()
    for r in range(n):                    # Przechodzimy po każdym wierszu (r = wiersz od 0 do n-1)
        wiersz = []
        for c in range(n):                # Przechodzimy po każdej kolumnie (c = kolumna od 0 do n-1)
            nr = r * n + c + 1            # Przeliczamy współrzędne (r, c) na numer pola od 1 do n*n
            # Jeśli pole jest puste, pokazujemy jego numer pomocniczy; w przeciwnym razie symbol 'X' lub 'O'
            znak = str(nr) if plansza[r][c] == PUSTE else plansza[r][c]
            wiersz.append(f" {znak:>{szer}} ")  # Wyrównujemy tekst do prawej strony
        print("|".join(wiersz))           # Wypisujemy wiersz rozdzielony pionowymi kreskami '|'
        if r < n - 1:
            print(linia)                  # Po każdym wierszu (oprócz ostatniego) rysujemy poziomą kreskę
    print()


# =====================================================================
# KROK 2: SPRAWDZANIE STANU GRY (LINIE, WYGRANA, REMIS, WOLNE POLA)
# =====================================================================
def pobierz_linie(plansza):
    """
    Pobiera wszystkie możliwe linie z planszy, w których można wygrać:
    - wszystkie wiersze (poziomo),
    - wszystkie kolumny (pionowo),
    - przekątną główną (od lewego-górnego rogu do prawego-dolnego),
    - przekątną boczną (od prawego-górnego rogu do lewego-dolnego).
    
    Dzięki tej jednej funkcji nie musimy powielać sprawdzania wierszy i kolumn
    w kilku różnych miejscach programu.
    """
    n = len(plansza)
    linie = []

    # 1. Dodajemy wszystkie wiersze oraz kolumny
    for i in range(n):
        linie.append(plansza[i])                              # Wiersz i
        linie.append([plansza[r][i] for r in range(n)])       # Kolumna i

    # 2. Dodajemy obie przekątne
    linie.append([plansza[i][i] for i in range(n)])           # Przekątna główna: pola (0,0), (1,1), (2,2)...
    linie.append([plansza[i][n - 1 - i] for i in range(n)])   # Przekątna boczna: pola (0,2), (1,1), (2,0)...

    return linie


def sprawdz_zwyciezce(plansza):
    """
    Sprawdza, czy któryś z graczy ułożył pełną linię o długości N.
    Zwraca:
    - 'X' jeśli wygrał gracz X,
    - 'O' jeśli wygrał gracz O,
    - None jeśli nikt jeszcze nie wygrał.
    """
    for linia in pobierz_linie(plansza):
        # Sprawdzamy, czy pierwsze pole linii nie jest puste
        # ORAZ czy wszystkie pozostałe pola w tej linii mają identyczny znak
        if linia[0] != PUSTE and all(pole == linia[0] for pole in linia):
            return linia[0]  # Zwracamy zwycięski symbol
    return None


def czy_koniec(plansza):
    """
    Sprawdza, czy gra dobiegła końca.
    Gra kończy się, gdy:
    1. Ktoś wygrał (mamy zwycięzcę), LUB
    2. Plansza jest całkowicie zapełniona (remis - brak wolnych pól).
    """
    if sprawdz_zwyciezce(plansza) is not None:
        return True
    # Zwraca True, jeśli na całej planszy nie ma już ani jednej spacji PUSTE
    return all(pole != PUSTE for wiersz in plansza for pole in wiersz)


def wolne_pola(plansza):
    """
    Zwraca listę współrzędnych (wiersz, kolumna) wszystkich niezajętych pól.
    Wykorzystywane przez Minimax do sprawdzenia, jakie ruchy są dozwolone.
    """
    n = len(plansza)
    return [(r, c) for r in range(n) for c in range(n) if plansza[r][c] == PUSTE]


# =====================================================================
# KROK 3: FUNKCJA HEURYSTYCZNA (DLA OGRANICZONEJ GŁĘBOKOŚCI)
# =====================================================================
def ocena_heurystyczna(plansza, symbol_ai, symbol_gracza):
    """
    Ocenia stan planszy, gdy algorytm Minimax osiągnie limit głębokości,
    a gra jeszcze się nie zakończyła (nikt nie wygrał i nie ma remisu).
    
    Logika heurystyki:
    Przeglądamy każdą linię (wiersz, kolumnę, obie przekątne):
    - Jeśli w linii stoją ZARÓWNO znaki AI, JAK I człowieka:
        Linia jest 'zablokowana' – żaden gracz już w niej nie ułoży wygranej (0 pkt).
    - Jeśli w linii są TYLKO znaki AI i puste pola:
        Dodajemy punkty rosnąco: 1 znak = +1 pkt, 2 znaki = +10 pkt, 3 znaki = +100 pkt.
    - Jeśli w linii są TYLKO znaki człowieka i puste pola:
        Odejmujemy punkty (zagrożenie wygraną gracza): 1 znak = -1 pkt, 2 = -10 pkt, 3 = -100 pkt.
    
    Wynik dodatni oznacza przewagę komputera, wynik ujemny oznacza przewagę człowieka.
    """
    wynik = 0
    for linia in pobierz_linie(plansza):
        ile_ai = linia.count(symbol_ai)
        ile_gracza = linia.count(symbol_gracza)

        # Linia zablokowana (oba symbole obecne) – ignorujemy
        if ile_ai > 0 and ile_gracza > 0:
            continue

        # Szansa dla AI (punktacja potęgowa 10^(k-1): 1, 10, 100...)
        if ile_ai > 0:
            wynik += 10 ** (ile_ai - 1)

        # Zagrożenie ze strony gracza (komputer musi to blokować)
        elif ile_gracza > 0:
            wynik -= 10 ** (ile_gracza - 1)

    return wynik


# =====================================================================
# KROK 4: REKURENCYJNY ALGORYTM MINIMAX
# =====================================================================
def minimax(plansza, glebokosc, czy_max, max_glebokosc, symbol_ai, symbol_gracza):
    """
    Rekurencyjny algorytm Minimax z ograniczeniem głębokości.
    
    Parametry:
    - plansza: aktualny stan gry
    - glebokosc: ile ruchów w głąb drzewa gry już zrobiliśmy
    - czy_max: True jeśli teraz symulujemy ruch komputera (gracz MAX),
               False jeśli symulujemy ruch człowieka (gracz MIN)
    - max_glebokosc: maksymalna głębokość przeszukiwania (limit)
    - symbol_ai: znak komputera ('X' lub 'O')
    - symbol_gracza: znak człowieka ('O' lub 'X')
    
    Zwraca:
    Liczbową ocenę danej sytuacji na planszy.
    """
    # -------------------------------------------------------------
    # WARUNKI BAZOWE (sprawdzamy czy dotarliśmy do końca gry):
    # -------------------------------------------------------------
    zwyciezca = sprawdz_zwyciezce(plansza)
    
    # 1. Wygrał komputer (MAX)
    # Odejmujemy głębokość, aby komputer preferował wygraną w MNIEJSZEJ liczbie ruchów!
    # Np. wygrana w 1 ruchu: 1000 - 1 = 999 (lepiej niż wygrana w 4 ruchach: 1000 - 4 = 996).
    if zwyciezca == symbol_ai:
        return 1000 - glebokosc

    # 2. Wygrał człowiek (MIN)
    # Dodajemy głębokość, aby komputer opóźniał ewentualną przegraną najdłużej jak się da.
    if zwyciezca == symbol_gracza:
        return -1000 + glebokosc

    # 3. Remis (brak wolnych pól i nikt nie wygrał)
    if not wolne_pola(plansza):
        return 0

    # 4. Osiągnięto limit głębokości (optymalizacja dla plansz > 3x3)
    # Zamiast liczyć dalej miliardy stanów, oceniamy planszę funkcją heurystyczną.
    if glebokosc >= max_glebokosc:
        return ocena_heurystyczna(plansza, symbol_ai, symbol_gracza)

    # -------------------------------------------------------------
    # KROK REKURENCYJNY:
    # -------------------------------------------------------------
    if czy_max:
        # TURA KOMPUTERA (MAX) – komputer chce zmaksymalizować swój wynik
        najlepszy = -float("inf")
        for r, c in wolne_pola(plansza):
            plansza[r][c] = symbol_ai  # Krok 1: Wykonaj próbny ruch
            
            # Krok 2: Wywołaj rekurencyjnie minimax dla kolejnego poziomu (teraz tura przeciwnika, czyli czy_max=False)
            wynik = minimax(plansza, glebokosc + 1, False, max_glebokosc, symbol_ai, symbol_gracza)
            
            plansza[r][c] = PUSTE      # Krok 3: Cofnij ruch (tzw. BACKTRACKING – przywracamy planszę do stanu pierwotnego)
            najlepszy = max(najlepszy, wynik)  # Wybieramy największą z ocen
        return najlepszy

    else:
        # TURA PRZECIWNIKA (MIN) – człowiek chce zminimalizować wynik komputera
        najlepszy = float("inf")
        for r, c in wolne_pola(plansza):
            plansza[r][c] = symbol_gracza  # Krok 1: Próbny ruch gracza
            
            # Krok 2: Rekurencja dla tury komputera (czy_max=True)
            wynik = minimax(plansza, glebokosc + 1, True, max_glebokosc, symbol_ai, symbol_gracza)
            
            plansza[r][c] = PUSTE          # Krok 3: Cofnij ruch (backtracking)
            najlepszy = min(najlepszy, wynik)      # Przeciwnik wybiera najmniejszą (najgorszą dla AI) ocenę
        return najlepszy


# =====================================================================
# KROK 5: WYBÓR NAJLEPSZEGO RUCHU PRZEZ KOMPUTER
# =====================================================================
def ruch_komputera(plansza, max_glebokosc, symbol_ai, symbol_gracza):
    """
    Przegląda wszystkie dostępne wolne pola na planszy i za pomocą
    algorytmu Minimax wybiera to, które przyniesie komputerowi najwyższy wynik.
    """
    najlepsza_ocena = -float("inf")
    najlepszy_ruch = None

    # Testujemy każde wolne pole na aktualnej planszy
    for r, c in wolne_pola(plansza):
        plansza[r][c] = symbol_ai  # Wykonujemy ruch testowy
        
        # Pytamy Minimax: jak dobra jest ta sytuacja?
        # Zaczynamy od głębokości 1, a kolejny ruch w drzewie należy do przeciwnika (czy_max=False)
        ocena = minimax(plansza, glebokosc=1, czy_max=False,
                        max_glebokosc=max_glebokosc, symbol_ai=symbol_ai, symbol_gracza=symbol_gracza)
        
        plansza[r][c] = PUSTE      # Cofamy ruch testowy

        # Jeśli ta ocena jest lepsza niż dotychczasowe, zapamiętujemy ten ruch
        if ocena > najlepsza_ocena:
            najlepsza_ocena = ocena
            najlepszy_ruch = (r, c)

    return najlepszy_ruch


# =====================================================================
# KROK 6: POBIERANIE RUCHU OD GRACZA
# =====================================================================
def pobierz_ruch_gracza(plansza):
    """
    Pobiera od użytkownika numer wolnego pola (od 1 do N*N).
    Pilnuje, aby wpisana wartość była poprawną liczbą i wskazywała niezajęte pole.
    """
    n = len(plansza)
    max_pole = n * n

    while True:
        try:
            wpis = input(f"Twój ruch (wybierz wolne pole 1-{max_pole}): ").strip()
            nr = int(wpis)
            # Sprawdzamy, czy podana liczba mieści się w zakresie planszy
            if 1 <= nr <= max_pole:
                # Przeliczamy numer pola 1..N*N na współrzędne wiersza (r) i kolumny (c)
                r = (nr - 1) // n
                c = (nr - 1) % n
                
                # Upewniamy się, że pole nie jest już zajęte
                if plansza[r][c] == PUSTE:
                    return r, c
                print("To pole jest już zajęte! Wybierz inne.")
            else:
                print(f"Błąd: Podaj liczbę od 1 do {max_pole}.")
        except ValueError:
            print("Błąd: Wpisz poprawną liczbę całkowitą!")
        except (EOFError, KeyboardInterrupt):
            print("\nKoniec gry.")
            sys.exit(0)


# =====================================================================
# KROK 7: GŁÓWNA PĘTLA ROZGRYWKI I MENU POCZĄTKOWE
# =====================================================================
def graj():
    """
    Konfiguruje parametry gry (rozmiar planszy, głębokość, pierwszy gracz)
    oraz prowadzi naprzemienną rozgrywkę aż do zakończenia.
    """
    print("=" * 50)
    print("   GRA W KÓŁKO I KRZYŻYK – ALGORYTM MINIMAX")
    print("   Podstawy Sztucznej Inteligencji (PW)")
    print("=" * 50)

    try:
        # 1. Wybór rozmiaru planszy (domyślnie 3x3)
        odp_n = input("\n1. Rozmiar planszy N [domyślnie 3 dla 3x3, wciśnij Enter]: ").strip()
        n = int(odp_n) if odp_n else 3

        # 2. Wybór maksymalnej głębokości Minimax
        # Dla 3x3 pełne drzewo to 9 poziomów. Dla większych plansz (np. 4x4) domyślnie 3 poziomy.
        domyslna_d = 9 if n == 3 else 3
        odp_d = input(f"2. Maksymalna głębokość Minimax [Enter = {domyslna_d}]: ").strip()
        max_glebokosc = int(odp_d) if odp_d else domyslna_d

        # 3. Wybór pierwszego gracza (użytkownik lub komputer)
        print("\n3. Kto wykonuje pierwszy ruch?")
        print("   1 - Gracz (użytkownik)")
        print("   2 - Komputer (AI)")
        odp_kto = input("   Wybór [Enter = 1]: ").strip()

        if odp_kto == "2":
            kolej = "komputer"
            sym_ai, sym_gracz = "X", "O"  # Zaczynający gracz tradycyjnie gra krzyżykiem 'X'
        else:
            kolej = "gracz"
            sym_gracz, sym_ai = "X", "O"

    except (EOFError, KeyboardInterrupt):
        print("\nWyjście z gry.")
        return

    # Inicjalizujemy pustą planszę N x N wypełnioną spacjami
    plansza = [[PUSTE for _ in range(n)] for _ in range(n)]
    rysuj_plansze(plansza)

    # -------------------------------------------------------------
    # PĘTLA ROZGRYWKI (wykonuje się tak długo, aż gra się nie skończy)
    # -------------------------------------------------------------
    while not czy_koniec(plansza):
        if kolej == "gracz":
            print(f"--- Tura Gracza [{sym_gracz}] ---")
            r, c = pobierz_ruch_gracza(plansza)
            plansza[r][c] = sym_gracz  # Wstawiamy znak gracza na planszę
            kolej = "komputer"         # Przekazujemy turę komputerowi
        else:
            print(f"--- Tura Komputera [{sym_ai}] (Minimax analizuje ruch) ---")
            r, c = ruch_komputera(plansza, max_glebokosc, sym_ai, sym_gracz)
            plansza[r][c] = sym_ai     # Wstawiamy znak komputera na planszę
            print(f"Komputer zagrał na pole nr: {r * n + c + 1}")
            kolej = "gracz"            # Przekazujemy turę człowiekowi

        # Po każdym ruchu rysujemy zaktualizowaną planszę
        rysuj_plansze(plansza)

    # -------------------------------------------------------------
    # WYNIK GRY:
    # -------------------------------------------------------------
    zwyciezca = sprawdz_zwyciezce(plansza)
    print("=" * 40)
    if zwyciezca == sym_gracz:
        print(" BRAWO! Wygrałeś z komputerem! ")
    elif zwyciezca == sym_ai:
        print(" Komputer wygrał! ")
    else:
        print(" REMIS! Brak wolnych pól. ")
    print("=" * 40)


def main():
    """Punkt wejścia programu."""
    graj()


# Uruchomienie programu, jeśli plik jest wywołany bezpośrednio
if __name__ == "__main__":
    main()
