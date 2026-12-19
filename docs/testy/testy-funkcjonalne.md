# SCRUM-19 — Scenariusze testów funkcjonalnych

**Projekt:** System identyfikacji użytkowników biblioteki  
**Cel:** Weryfikacja poprawności działania funkcji systemu po integracji modułów.  
**Stan dokumentu:** Plan testów — scenariusze nie zostały jeszcze wykonane.

## Scenariusze testowe

| ID | Scenariusz | Kroki testowe | Oczekiwany rezultat | Status |
|---|---|---|---|---|
| TF-01 | Wygenerowanie identyfikatora QR | Utwórz nowy identyfikator w panelu administracyjnym. | System generuje identyfikator i przypisuje go do właściwego użytkownika. | Nieuruchomiony |
| TF-02 | Równoczesne generowanie na dwóch stanowiskach | Uruchom generowanie nowych identyfikatorów równocześnie na dwóch stanowiskach. | Powstają różne identyfikatory; baza nie dopuszcza duplikatów. | Nieuruchomiony |
| TF-03 | Odczyt prawidłowego QR | Pokaż kamerze aktywny kod QR użytkownika testowego. | System odczytuje identyfikator i pozytywnie go weryfikuje. | Nieuruchomiony |
| TF-04 | Odczyt nieznanego QR | Pokaż kod zawierający identyfikator nieistniejący w bazie. | System odrzuca identyfikator jako nieznany. | Nieuruchomiony |
| TF-05 | Odczyt unieważnionego QR | Unieważnij identyfikator, a następnie pokaż go kamerze. | System odrzuca nieaktywny identyfikator. | Nieuruchomiony |
| TF-06 | Jeden QR widoczny przez wiele klatek | Trzymaj ten sam aktywny kod przed kamerą przez 10 sekund bez przerwy. | Powstaje tylko jedno zdarzenie odczytu dla ciągłej prezentacji kodu. | Nieuruchomiony |
| TF-07 | Ponowne pokazanie QR | Pokaż aktywny kod, usuń go z kadru, a następnie pokaż ponownie. | Po ponownym pokazaniu powstaje nowe zdarzenie odczytu. | Nieuruchomiony |
| TF-08 | Obraz bez kodu QR | Skieruj kamerę na obszar bez kodu. | System nie zgłasza identyfikatora i nie zapisuje zdarzenia odczytu. | Nieuruchomiony |
| TF-09 | Zapis zdarzenia w bazie | Pokaż aktywny QR i sprawdź zapis w bazie danych. | Zdarzenie zawiera odpowiedni identyfikator i czas odczytu. | Nieuruchomiony |
| TF-10 | Wyświetlenie historii w panelu | Wykonaj odczyt, a następnie otwórz historię lub statystyki w panelu. | W panelu widoczne jest odpowiadające mu zdarzenie. | Nieuruchomiony |
| TF-11 | Utrata połączenia z kamerą | Podczas działania systemu przerwij dostęp do strumienia kamery. | System sygnalizuje błąd i nie zapisuje fikcyjnych odczytów. | Nieuruchomiony |
| TF-12 | Praca bez internetu | Odłącz dostęp do internetu przy zachowanej łączności LAN. | Odczyt, weryfikacja i zapis działają lokalnie. | Nieuruchomiony |
| TF-13 | Utrata połączenia stanowiska z API | Przerwij połączenie jednego stanowiska z lokalnym API, a następnie je przywróć. | Panel informuje o braku komunikacji; po przywróceniu połączenia można ponownie wykonywać operacje. | Nieuruchomiony |

## Rejestrowanie wyników

Dla każdego wykonanego testu należy zapisać datę, wersję systemu lub commit, rzeczywisty wynik, status (`PASS`, `FAIL`, `BLOCKED`) i ewentualne zgłoszenie błędu w Jirze. Do czasu wykonania testów używamy statusu „Nieuruchomiony”.

## Uwagi

- Do testów stosujemy wyłącznie sztuczne identyfikatory i konta testowe.
- TF-01, TF-05, TF-07 i TF-10 należy zweryfikować względem ostatecznie zatwierdzonych zasad wydawania, unieważniania i prezentacji identyfikatorów oraz zakresu panelu.
- Testy skuteczności odczytu (minimum 91%), czasu identyfikacji i wydajności sprzętu są objęte osobnym zadaniem SCRUM-21.
- Wynik `BLOCKED` oznacza, że testu nie da się przeprowadzić z powodu brakującej funkcjonalności lub niedostępnego środowiska; nie jest równoznaczny z niepowodzeniem testu.
