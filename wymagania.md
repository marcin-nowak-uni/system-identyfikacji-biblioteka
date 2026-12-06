# Specyfikacja wymagań – system identyfikacji użytkowników biblioteki

**Projekt:** System identyfikacji użytkowników biblioteki z wykorzystaniem przetwarzania brzegowego (Edge Computing)  
**Powiązane zadanie Jira:** SCRUM-11: 2. Określenie wymagań, kryteriów sukcesu i zasad ochrony danych 
**Wersja:** 0.2, 06.12.2026  
**Status:** projekt do weryfikacji

## 1. Cel i zakres

Celem jest wykonanie prototypu, który za pomocą kamery sieciowej odczytuje kod QR przypisany użytkownikowi, sprawdza jego ważność we wspólnej bazie danych i rejestruje **zdarzenie odczytu i identyfikacji**. Analiza obrazu i podstawowa logika systemu działają lokalnie na komputerze brzegowym, bez zależności od usług chmurowych. System udostępnia prosty panel administracyjny oraz dane do oceny skuteczności i wydajności.

**Zakres projektu:** generowanie i odczytywanie kodów QR, baza użytkowników i identyfikatorów, rejestr zdarzeń identyfikacji, panel administracyjny, testy i dokumentacja.

Pojedyncze zdarzenie oznacza skuteczny odczyt i weryfikację przedstawionego identyfikatora. Liczba zdarzeń nie jest równoznaczna z liczbą osób, które fizycznie weszły do biblioteki.

## 2. Wymagania funkcjonalne

| ID | Wymaganie | Sposób weryfikacji |
|---|---|---|
| F-01 | System pobiera obraz z **kamery sieciowej o rozdzielczości co najmniej 1920 × 1080** i sygnalizuje brak połączenia. | Pokaz strumienia oraz próba odłączenia kamery. |
| F-02 | System wykrywa i dekoduje kody QR z obrazu kamery. | Odczyt kodów wydrukowanych i wyświetlanych na telefonie w określonych warunkach. |
| F-03 | System tworzy nieprzewidywalne, unikalne identyfikatory QR i przypisuje je użytkownikom testowym. | Generowanie identyfikatorów, w tym równoczesne żądania z dwóch stanowisk. |
| F-04 | System weryfikuje identyfikator we wspólnej bazie danych, sprawdzając jego istnienie i status aktywności. | Próby z kodami aktywnymi, nieaktywnymi i nieznanymi. |
| F-05 | Prawidłowa identyfikacja powoduje zapis **zdarzenia odczytu** z identyfikatorem użytkownika i znacznikiem czasu. | Kontrola zapisów w bazie po odczycie. |
| F-06 | System obsługuje błędy: nieczytelny QR, brak identyfikatora, błąd walidacji, brak połączenia z kamerą lub bazą oraz utratę sesji. | Testy negatywne i obserwacja komunikatów oraz spójności danych. |
| F-07 | Panel administracyjny pokazuje historię zdarzeń identyfikacji i podstawowe statystyki poprawnych oraz niepoprawnych prób. | Porównanie danych w panelu z danymi testowymi. |
| F-08 | Moduły odczytu, weryfikacji i rejestracji działają **bez dostępu do internetu**, z wykorzystaniem lokalnej sieci i zasobów. | Odłączenie internetu przy zachowaniu łączności lokalnej z kamerą i API. |
| F-09 | Dwa stanowiska korzystają z **jednego lokalnego API i wspólnej bazy SQLite**. Baza wymusza unikalność identyfikatorów, a aplikacja obsługuje kolizje przy równoczesnym generowaniu. | Równoległe żądania utworzenia identyfikatorów z dwóch stanowisk. |
| F-10 | Operacje modyfikujące dane są realizowane transakcyjnie; niepowodzenie nie pozostawia częściowo zapisanych danych. | Testy błędów zapisu i wymuszonego przerwania operacji. |
| F-11 | Jedno nieprzerwane prezentowanie kodu QR przed kamerą powoduje zarejestrowanie jednego zdarzenia. Nowa próba może nastąpić po zniknięciu kodu z obrazu na ustalony czas i jego ponownym pokazaniu. | Utrzymywanie kodu w polu widzenia i ponowne pokazanie po jego usunięciu. |

## 3. Wymagania niefunkcjonalne i kryteria akceptacji

| ID | Wymaganie / kryterium | Pomiar |
|---|---|---|
| N-01 | **Co najmniej 91% poprawnych odczytów i identyfikacji QR** w uzgodnionych warunkach. | Liczba prób zakończonych poprawną identyfikacją / liczba prób z ważnymi kodami × 100%. |
| N-02 | **Co najmniej 91% prób z ważnymi kodami kończy się poprawną identyfikacją i zapisem zdarzenia w czasie krótszym niż 2 sekundy.** | Pomiar od chwili pełnej widoczności kodu w ustalonym obszarze kamery do potwierdzenia identyfikacji i zapisu; do mianownika wlicza się również próby nieudane i przekraczające limit. |
| N-03 | Testy obejmują różne nośniki kodów, odległości, kąty i oświetlenie, a także nieprawidłowe identyfikatory i ponowne odczyty. | Scenariusze i wyniki raportowane oddzielnie dla poszczególnych kategorii. |
| N-04 | Raport obejmuje FPS strumienia kamery, FPS przetwarzania, opóźnienie identyfikacji oraz użycie CPU, RAM i — jeśli wykorzystywane — GPU. | Pomiary na rzeczywiście użytej i opisanej konfiguracji sprzętu. |
| N-05 | Testy docelowe wykorzystują **kamerę sieciową minimum 1080p** i komputer z kartą **NVIDIA GeForce RTX 2060**. Pozostałe parametry sprzętu są dokumentowane po wskazaniu stanowiska testowego. | Opis użytego urządzenia i protokół pomiarów. |
| N-06 | Środowisko daje się odtworzyć z repozytorium dzięki Dockerowi, migracjom bazy i seederom. | Uruchomienie na czystym środowisku według instrukcji. |
| N-07 | Dostęp do panelu i danych jest ograniczony do osób upoważnionych. | Kontrola logowania/uprawnień i próby dostępu bez uprawnień. |


## 4. Przykładowy plan testów

Poniższy rozkład jest propozycją roboczą; docelowe warunki, odległości, kąty i sposób pomiaru zostaną zatwierdzone przed testami.

| Kategoria | Scenariusz | Liczba prób | Oczekiwany wynik |
|---|---|---:|---|
| Ważne kody | Wydruk, standardowe oświetlenie | 30 | Poprawny odczyt i zapis; pomiar czasu. |
| Ważne kody | Kod na ekranie telefonu | 20 | Poprawny odczyt i zapis; pomiar czasu. |
| Ważne kody | Kod ustawiony pod kątem | 20 | Poprawny odczyt i zapis; pomiar czasu. |
| Ważne kody | Różne odległości od kamery | 15 | Poprawny odczyt i zapis; pomiar czasu. |
| Ważne kody | Słabsze oświetlenie | 15 | Poprawny odczyt i zapis; pomiar czasu. |
| **Suma: ważne kody** | | **100** | **Minimum 91 poprawnych identyfikacji oraz minimum 91 poprawnych identyfikacji z zapisem poniżej 2 s.** |
| Kody nieprawidłowe | Nieznane identyfikatory | 20 | Prawidłowe odrzucenie. |
| Kody nieprawidłowe | Nieaktywne identyfikatory | 20 | Prawidłowe odrzucenie. |
| Powtarzanie QR | Kod pozostaje przed kamerą; następnie znika i pojawia się ponownie | 20 | Jedno zdarzenie na nieprzerwaną prezentację; prawidłowe uzbrojenie ponownego odczytu. |
| Współbieżność | Równoczesne generowanie identyfikatorów z dwóch stanowisk | 20 par żądań | Brak powtórzonych identyfikatorów; spójność zapisów. |

Osobno przeprowadza się test działania bez internetu, odłączenia kamery oraz obsługi błędów bazy danych. Wyniki tych testów nie są dodawane do mianownika wskaźników 91%.

## 5. Wymagania dotyczące danych i bazy

- Przed implementacją przygotować schemat relacyjny bazy danych.
- Stosować klucze główne i obce, indeksy, `UNIQUE` i inne ograniczenia po stronie bazy; nie polegać wyłącznie na sprawdzeniach wykonywanych przez aplikację.
- Określić sposób usuwania rekordów: usuwanie logiczne lub trwałe, ograniczenia referencyjne i uzasadnione użycie `ON DELETE CASCADE`, szczególnie w tabelach pośredniczących i historii zdarzeń.
- Dobrać typy czasu do znaczenia danych (`TIME` dla godziny bez daty, `TIMESTAMP` lub odpowiednik dla momentu zdarzenia); ustalić strefę czasową i precyzję zapisu.
- Tworzyć i aktualizować schemat przez **migracje**, a dane startowe i testowe wprowadzać **seederami**. Skrypty migracji i seederów przechowywać w Git.
- Pliki lokalnej bazy, `.env`, klucze i tokeny wykluczyć z repozytorium za pomocą `.gitignore` i odpowiedniej organizacji dostępu.
- Zapewnić atomowość operacji i obsługę błędów walidacji, utraty sesji oraz błędów połączenia.
- **Jedna instancja lokalnego API** obsługuje żądania obu stanowisk i zapisuje dane do wspólnego pliku bazy SQLite. Stanowiska nie współdzielą bezpośrednio pliku bazy przez sieć. Ograniczenie `UNIQUE` i obsługa kolizji zapewniają unikalność identyfikatorów; sam timestamp z dokładnością do mikrosekund jej nie gwarantuje.
- Rozróżnić unikalność nadawanych identyfikatorów od eliminacji wielokrotnych odczytów w kolejnych klatkach. Ponowne odczyty są obsługiwane przez stan modułu kamery: jedno nieprzerwane pokazanie kodu jest jedną próbą identyfikacji.

## 6. Zasady ochrony danych i bezpieczeństwa

1. **Dane prototypu:** do testów używa się wyłącznie **syntetycznych kont i identyfikatorów**, niezwiązanych z rzeczywistymi użytkownikami biblioteki. Nie pozyskuje się danych rzeczywistych czytelników.
2. **Minimalizacja:** kod QR zawiera losowy identyfikator, a nie imię, nazwisko czy PESEL; w systemie rejestruje się tylko dane niezbędne do identyfikacji i ewidencji zdarzeń.
3. **Lokalność:** obraz jest analizowany na urządzeniu brzegowym; podczas normalnej pracy nie przechowuje się nagrań ani nie przesyła strumienia obrazu do chmury.
4. **Dane po wdrożeniu:** po uruchomieniu systemu w bibliotece wykorzystanie rzeczywistych danych czytelników i zarządzanie nimi należy do biblioteki jako administratora danych.
5. **Regulamin i zgody przy wdrożeniu:** biblioteka odpowiada za uwzględnienie systemu w regulaminie, przekazanie użytkownikom wymaganych informacji o przetwarzaniu danych oraz zapewnienie właściwej podstawy prawnej i wymaganych zgód, gdy zgoda jest odpowiednią podstawą. Sposób uzyskania zgody musi spełniać wymóg dobrowolności; sama akceptacja regulaminu nie zastępuje ważnej zgody.
6. **Kontrola dostępu:** panel i baza są dostępne wyłącznie dla uprawnionych osób; stosuje się uwierzytelnianie, odpowiednie uprawnienia i ochronę danych dostępowych.
7. **Bezpieczeństwo połączeń:** kamera, komputer i lokalne API działają w zaufanej sieci; transmisja oraz dostęp z innych sieci wymagają odpowiednich zabezpieczeń.
8. **Retencja po wdrożeniu:** biblioteka określa okres przechowywania identyfikatorów, historii zdarzeń i logów zgodnie z celami przetwarzania i obowiązującymi przepisami. W prototypie usuwa się dane syntetyczne po zakończeniu prac, jeśli nie są już potrzebne do odtworzenia testów.

## 7. Parametry do uzupełnienia przed pomiarami

- Producent i model kamery sieciowej, jej rzeczywista rozdzielczość i liczba klatek na sekundę.
- Konfiguracja komputera testowego: procesor, pamięć RAM, karta NVIDIA RTX 2060, system operacyjny i wersje oprogramowania.
- Ustawienie kamery, zakres odległości od kodu oraz warunki oświetleniowe stosowane w scenariuszach.
- Czas nieobecności kodu w obrazie wymagany do rozpoczęcia nowej próby identyfikacji.

### Odniesienia

- UODO — „Zgoda nie zawsze jest podstawą przetwarzania danych”: https://uodo.gov.pl/pl/701/4467
- Komisja Europejska — zakres RODO, anonimizacja i pseudonimizacja: https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/application-gdpr_en
- EROD — wytyczne 3/2019 dotyczące urządzeń wideo: https://www.edpb.europa.eu/documents/guideline/guidelines-32019-on-processing-of-personal-data-through-video-devices_pl
