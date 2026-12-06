# NOVA / REL — potencjalna ewolucja modelu obliczeniowego

> Dokument przekazania kontekstu badawczego (research handoff) | 6 grudnia 2026 r.  
> Repozytorium: [clickbytes/NOVA](https://github.com/clickbytes/NOVA)  
> Niezależna gałąź: [research/rel-processor](https://github.com/clickbytes/NOVA/tree/research/rel-processor)  
> Status: synteza dyskusji po przeglądzie repozytoriów Clickbytes; kierunki i hipotezy do zbadania, nie zatwierdzona nowa teoria ani dowód przewagi sprzętowej.

## 0. Streszczenie i najważniejsze pytanie

Punktem wyjścia jest REL (Relational Emergence Language), minimalny model obliczeniowy rozwijany w NOVA. Po przeglądzie publicznych repozytoriów Clickbytes pojawiło się pytanie, czy warto zejść poniżej implementacji C i x86-64 Assembly oraz zaprojektować własny procesor relacyjny. Dalsza dyskusja przesunęła środek ciężkości z samego procesora na uniwersalny format obliczeń, a następnie na jeszcze bardziej fundamentalny problem: **czy można ograniczyć koszt obliczeń przez zmianę reprezentacji problemu w zależności od informacji, którą chcemy uzyskać, przy zachowaniu wymaganej poprawności?**

Potencjalna ewolucja:

```text
REL-CORE / REL-ASM
    |  minimalna semantyka relacyjna
    v
REL-ISA / REL-RTL / REL-GATE
    |  natywna realizacja sprzętowa, pomiar kosztów
    v
REL-URF
    |  wspólny format dla grafów, tensorów, siatek i zdarzeń
    v
REL-O (observable-directed relational execution)
    |  wybór wystarczającej reprezentacji dla określonego wyniku
    v
REL RESOLUTION ENGINE (hipotetyczna architektura)
       wykonanie, kontrola warunków, redukcja, ponowna ocena
```

Nie jest to zatwierdzona sekwencja zastępowania poprzednich modeli. Każda warstwa może być niezależnie użyteczna, a kierunki URF i REL-O mogą zostać odrzucone. REL-CORE i istniejące wyniki ASM-002 pozostają punktem odniesienia. Nie zakłada się, że uniwersalność reprezentacji oznacza uniwersalność fizyczną, przewagę obliczeniową ani możliwość rozwiązania dowolnego problemu.

Najbardziej obiecująca **hipoteza**, a nie wynik: REL może służyć jako wspólny mechanizm wykonywania transformacji na powiązanych stanach, ze szczególnym naciskiem na to, jakie informacje są konieczne do wyznaczenia zadanego obserwowalnego rezultatu.

---

## 1. Kontekst po audycie repozytoriów Clickbytes

Przegląd dotyczył siedmiu publicznych repozytoriów utworzonych po `half-life-3-demo`: NOVA, NICEIL, RELIVE, BABE, SENSILICA, MATTER oraz UUL. Zauważono wspólną tendencję do upraszczania fundamentalnych warstw technologii, zamiast budowania wyłącznie aplikacji końcowych.

| Projekt | Kierunek | Związek z ewolucją REL |
|---|---|---|
| NOVA | Relacyjny model obliczeń | Rdzeń semantyczny, wykonanie, architektura sprzętowa |
| MATTER | Kontekstowe reprezentacje informacji i materii | Semantyka częściowej wiedzy, rozróżnienie ewolucji fizycznej i epistemicznej |
| NICEIL | Konfiguracje i stabilność materii | Potencjalne rzeczywiste problemy fizyczne oraz dane porównawcze |
| SENSILICA | Architektury przetwarzania sensorycznego | Ewentualne testy przyrostowego przetwarzania i lokalności |
| RELIVE | Niezależność i cykl życia sprzętu | Wspólna filozofia prostoty, nie zależność wykonawcza |
| UUL | Uniwersalna warstwa użytkownika (koncepcja) | Brak koniecznego związku technicznego |
| BABE | Repozytorium inicjalizacyjne w chwili audytu | Brak danych do przypisania roli |

NOVA wyróżniała się udokumentowaną implementacją i testami, w przeciwieństwie do projektów znajdujących się przede wszystkim na etapie hipotez i planowania. Nie oznacza to potwierdzonego przełomu. Audyt nie odtwarzał niezależnie eksperymentów.

Możliwa synergia: NOVA zapewnia mechanizm wykonawczy, MATTER semantykę reprezentacji, NICEIL problemy z domeny fizyki. SENSILICA może w przyszłości dostarczyć przypadki z danymi zmieniającymi się częściowo w czasie. **Nie wymuszać połączenia repozytoriów ani wspólnego silnika przed walidacją interfejsów.**

## 2. Stan wyjściowy: REL-ASM / ASM-002

Źródła: [specyfikacja ASM-002](https://github.com/clickbytes/NOVA/blob/main/docs/REL_VM_ASM002.md), [kod Assembly](https://github.com/clickbytes/NOVA/blob/main/native/rel_vm.S), [kod C](https://github.com/clickbytes/NOVA/blob/main/native/rel_vm.c), [raport](https://github.com/clickbytes/NOVA/blob/main/analysis/ASM002_REPORT.md).

Stan odnotowany podczas przeglądu: NOVA v0.2.0, bazowy commit `5e6eeb9bd3b2f26028be299f1eb59fb1355a8975`.

| Instrukcja | Semantyka |
|---|---|
| `NEW d` | Przydziel nową tożsamość obiektu; zapis do rejestru zerowego odrzuca referencję, ale nie alokację |
| `GET d, base, label` | Odczytaj relację obiektu wskazanego przez rejestr bazowy |
| `SET base, label, target` | Ustaw relację; null jako cel usuwa relację, null jako baza powoduje błąd |
| `COPY d, source` | Skopiuj referencję |
| `JEQ left, right, pc` | Skocz, jeżeli referencje są równe |
| `HALT` | Zakończ wykonanie |

Parametry konkretnego eksperymentalnego backendu: 16 rejestrów 32-bitowych, R0 = null, 32 obiekty o kolejnych identyfikatorach, cztery etykiety relacji na obiekt, 128 komórek relacji, brak usuwania i ponownego użycia identyfikatorów, instrukcja 16-bajtowa. Istnieje format binarny REL1; nie należy mylić go z proponowanym formatem sprzętowym.

Raport repozytorium opisuje 20 000 programów, 300 874 porównań stanów i zero rozbieżności pomiędzy implementacjami C i ASM. 8 396 programów zakończyło się HALT, 1 558 wyczerpaniem programu, 10 046 błędem wykonania. Zgodność obejmowała również stany błędów. Testy obejmowały m.in. arytmetykę unarną, maszyny dwulicznikowe i 4 608 przypadków osiągalności w małych grafach. To skończony test zgodności, nie dowód pełnej poprawności, wydajności ani uniwersalności konkretnego ograniczonego backendu.

Otwarte kwestie głównego projektu: Q-0009 (precyzyjny wspólny rdzeń), Q-0010 (testy wielodomenowe), Q-0012 (dwukrawędziowe łańcuchy relacji), T-0002 (dokumentacja języka i przykłady). Nie zamykać ich tylko dlatego, że otwarto nową gałąź.

### 2.1. Co nie wynika z minimalizmu

Sześć instrukcji nie oznacza sześciu bramek, małej całkowitej powierzchni procesora ani małej liczby cykli. Złożoność może zostać przeniesiona do reprezentacji danych, kompilatora, pamięci i liczby wykonywanych instrukcji. Arytmetyka unarna nie jest odpowiednim domyślnym rozwiązaniem dla rzeczywistych symulacji numerycznych. Ręczne kodowanie instrukcji x86 w postaci binarnej zamiast ASM nie daje samo w sobie przyspieszenia.

## 3. Zejście poniżej ASM na obecnym komputerze

Nie trzeba kupować dodatkowego sprzętu, aby zaprojektować i przetestować cyfrowy model własnego procesora. Na typowym PC można wykonać symulację RTL, syntezę do bramek i eksperymentalny projekt fizyczny w dostępnej technologii. Dokładne wymagania zależą od rozmiaru projektu, systemu i narzędzi; nie znamy pełnej konfiguracji docelowego komputera.

| Poziom | Zadanie | Narzędzia przykładowe |
|---|---|---|
| Semantyka / ISA | Zamrożenie formatu instrukcji i zachowania maszyny | C, Python, testy różnicowe |
| RTL | Własny dekoder, rejestry, automat sterowania, pamięć relacji | SystemVerilog, Icarus Verilog, Verilator |
| Weryfikacja | Testy krokowe, asercje i własności formalne | SymbiYosys, GTKWave |
| Synteza | Mapowanie RTL na komórki logiczne | Yosys |
| Projekt fizyczny | Rozmieszczenie, trasowanie, analiza timing/PPA dla wybranej technologii | OpenROAD, odpowiedni PDK |
| Tranzystory | Szczegółowe badanie wybranych układów | ngspice |
| Fizyczna realizacja | FPGA lub produkcja ASIC | Wymaga sprzętu lub dostępu do produkcji; poza pierwszym etapem |

Wstępny kierunek: RTL i synteza, następnie ewentualnie projekt fizyczny. Nie zaczynać od własnej fizyki tranzystora. Wyniki symulacji, generic synthesis, oszacowania PPA oraz pomiary fizyczne muszą być rozróżniane.

## 4. Rodzina hipotetycznych procesorów REL

Nazwy robocze, nie istniejące produkty ani wersje ISA. Nie rozszerzać po cichu zamrożonej semantyki ASM-002.

| Wariant | Idea | Potencjalny zysk | Główna trudność |
|---|---|---|---|
| REL-S | Ścisły skalarny rdzeń 6 instrukcji | Prosty dekoder, zgodność semantyczna | Arytmetyka i zależności szeregowe |
| REL-C | Kompaktowe kodowanie i lokalna pamięć | Mniej transferów i dekodowania | Ograniczenia adresowania, dowód zgodności |
| REL-P | Równoległe operacje na relacjach | Przepustowość traversalu i propagacji | Konflikty pamięci, synchronizacja, dynamiczne zmiany |
| REL-H | Relacyjny silnik + jednostka numeryczna/wektorowa | Obliczenia fizyczne i gęste kernela | Powierzchnia, koszt danych, dokładność |
| REL-D | Rozproszone jednostki ze stanem lokalnym | Skalowanie dużych problemów | Podział grafu, komunikacja, nierównowaga obciążenia |
| REL-M | Obliczenia blisko pamięci | Mniej kosztownego przemieszczania danych | Technologia pamięci, weryfikacja i produkcja |

Minimalna architektura zawiera PC, dekoder, rejestry, pamięć relacyjną, alokator, kontrolę zakresów, statusy i liczniki. Warianty równoległe wymagają arbitrażu, kolejek, określenia semantyki zapisów, obsługi konfliktów i ograniczenia zasobów. Warianty rozszerzone mogą wymagać FPU, SIMD, DMA, ECC, kompilatora i runtime.

```text
                    REL program / descriptor
                               |
                       Decoder / scheduler
                          /           \
                Relational unit      Numerical unit
                traversal/events      scalar/vector/FP
                          \           /
                      Reduction / commit
                               |
                    Banked state / memory
                               |
                        Host / interconnect
```

Hipoteza architektoniczna: najbardziej interesujące może być zintegrowanie generatora dziedziny obliczeń, dostępu do danych i agregacji. Jednostki numeryczne są konieczne w wielu dziedzinach. Procesor nie powinien udawać, że mnożenie czy operacje zespolone są bezkosztowe tylko dlatego, że zostały ukryte pod jedną instrukcją.

## 5. Zastosowania i ograniczenia

Oceny poniżej są jakościowymi hipotezami dotyczącymi rozwiniętej architektury, a nie wynikami pomiarów. Lista 24 klas stanowi szkic przestrzeni testowej, nie statystycznie reprezentatywną próbę wszystkich obliczeń.

| Kategoria | Potencjalny wspólny kernel / redukcja | Dopasowanie | Przeszkoda lub baseline |
|---|---|---|---|
| 1. Grafy | BFS, traversal, sparse joins | Wysokie | CSR, GraphBLAS, dedykowane akceleratory |
| 2. Logika i constraints | Propagacja, przepisywanie | Wysokie | SAT/SMT, koszty wyszukiwania |
| 3. Zdarzenia dyskretne | Kolejki i lokalne zmiany | Wysokie | Priorytety, porządek zdarzeń |
| 4. Mechanika klasyczna | Więzy, kolizje, siły | Średnie–wysokie | Precyzja i integratory |
| 5. Dynamika molekularna | Listy sąsiedztwa, akumulacja sił | Wysokie dla hybrydy | LAMMPS, OpenMM, Anton; długi zasięg |
| 6. Chemia reaktywna | Zmienna topologia wiązań | Średnie–wysokie | Modele sił i ładunków |
| 7. Biomolekuły | Lokalna dynamika i topologia | Średnie–wysokie | Jakość modeli i skale czasowe |
| 8. Białka | Interakcje lokalne i przestrzenne | Warunkowe | Folding nie sprowadza się do grafu |
| 9. Materiały i kryształy | Defekty, lokalne sprzężenia | Średnie | Niejawne regularne siatki często tańsze |
| 10. Układy spinowe | Sąsiedztwo, Monte Carlo | Średnie–wysokie | GPU/stencil, detailed balance |
| 11. Plazma | PIC, gather/deposit | Średnie | Solvery pól, zachowanie ładunku |
| 12. Transport cząstek | Zdarzenia i geometria | Średnie–wysokie | Geant4, rozkłady losowe |
| 13. Fizyka jądrowa | Rzadkie operatory, sieci rozpadów | Warunkowe | Eksplozja przestrzeni stanów |
| 14. Lattice QCD | Stencil i sparse solvers | Niskie–średnie | QUDA, arytmetyka zespolona/SU(3) |
| 15. Fizyka atomowa | Operatory i przestrzenie bazowe | Warunkowe | DFT/HF/CC, gęsta algebra |
| 16. Kwantowe układy wielociałowe | Rzadkie Hamiltoniany, tensory | Warunkowe | Wykładnicza przestrzeń stanów w ogólnym przypadku |
| 17. Elektromagnetyzm | Adaptacyjne siatki, FDTD | Średnie | Regularne stencile i FFT |
| 18. CFD | Siatki, cząstki, lokalne zależności | Średnie | Solvery, warunki brzegowe |
| 19. Kosmologia | Drzewa, interakcje hierarchiczne | Średnie | Barnes–Hut/FMM, komunikacja |
| 20. Wieloskalowość | Sprzężenia i adaptacja rozdzielczości | Wysokie badawczo | Poprawność przejść między modelami |
| 21. AI/GNN | Message passing, agregacja | Średnie–wysokie | GPU, gęsta i rzadka algebra |
| 22. Robotyka/sensory | Zdarzenia, graf sceny | Średnie–wysokie | Opóźnienia, bezpieczeństwo |
| 23. Bazy danych/sieci | Joins, zależności, routing | Średnie–wysokie | Optymalizowane istniejące silniki |
| 24. Gęsta algebra / ogólne programy | GEMM, FFT, sterowanie | Niskie dla czystego REL | SIMD/GPU, ekosystem ISA |

W docelowym manifeście należy rozdzielić gęstą algebrę i programy ogólne, a także ustalić rozłączne klasy i dokładne przypadki. Liczba 24 jest robocza; próg procentowy wymaga stałego mianownika. Nie deklarować przewagi w całej kategorii na podstawie jednego toy benchmarku.

### 5.1. Od cząstek elementarnych do materii makroskopowej

```text
Pola kwantowe / cząstki elementarne
  -> hadrony i modele QCD
  -> jądra i stany jądrowe
  -> atomy i struktura elektronowa
  -> molekuły i wiązania
  -> materiały, fazy, biomolekuły
  -> układy makroskopowe
```

To hierarchia możliwych domen zastosowania, nie algorytm wyprowadzania całej fizyki. Każdy poziom ma odrębne modele efektywne, observables, zakresy ważności, jednostki i kryteria walidacji. Cząstki elementarne nie są po prostu węzłami klasycznego grafu. Nie da się przyjąć, że reprezentacja relacyjna usuwa wykładniczy koszt ogólnych stanów kwantowych. Możliwe jest natomiast badanie wspólnej organizacji obliczeń, adaptacji i sprzężeń między skalami.

## 6. Pierwsze modele kosztów i hipotetyczne zyski

### 6.1. Pamięć

W aktualnym ASM-002 same rejestry i komórki relacji zajmują `(16 + 32*4)*4 = 576 B`. Gdyby przechowywać wyłącznie poprawne referencje 0–32, wystarczyłoby 6 bitów na referencję, czyli 108 B idealnie upakowanego payloadu. Nie uwzględnia to kontroli błędów, licznika programu, kosztów adresowania i wyrównania, ani reprezentacji celowo niepoprawnych stanów testowych. Redukcja payloadu wynosi 81,25%, nie całego procesora. Istniejące rekordy instrukcji mają 128 bitów; 32-bitowe kodowanie dla ograniczonego PC jest kandydatem, nie przyjętym ISA.

Dla N obiektów, L stałych etykiet, E krawędzi, b bajtów na identyfikator i o bajtów na offset:

- Fixed slots: `N*L*b`.
- CSR: `(N+1)*o + E*b`, bez etykiet, właściwości, dodatkowych indeksów.
- Jawny graf wszystkich skierowanych par: `N*(N-1)*b`.

Przykład dla miliona obiektów i identyfikatorów 4 B: 16 MB przy czterech stałych relacjach; 20 000 004 B CSR przy czterech krawędziach na obiekt; 132 000 004 B przy 32 krawędziach; ok. 4 TB przy wszystkich jawnych parach. Dodatkowo 11 wartości FP64 na obiekt to 88 MB. Należy porównywać reprezentacje tej samej informacji, a nie różne problemy. Regularna lub generowana relacja nie musi być zapisywana jawnie.

### 6.2. Czas, przepustowość i narzut

Analityczny model z gałęzi: [cost_model.py](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/cost_model.py).

```text
T_optimistic = max(F/P, B/W, latency, network_time) + setup_nonoverlap
Speedup = 1 / ((1-f) + f/s + h)
```

F = koszt operacji, P = osiągana przepustowość arytmetyczna, B = transferowane bajty, W = przepustowość pamięci, f = przyspieszana część czasu bazowego, s = jej przyspieszenie, h = dodatkowy narzut w jednostkach czasu bazowego. Jest to optymistyczny model, nie kalibracja fizyczna.

| f | s | h | Przyspieszenie całego programu |
|---:|---:|---:|---:|
| 20% | 10x | 5% | 1,15x |
| 50% | 10x | 5% | 1,67x |
| 80% | 10x | 5% | 3,03x |
| 95% | 10x | 5% | 5,13x |
| 20% | 10x | 30% | 0,89x (spowolnienie) |

Dla 32 mln interakcji na krok, transfer 16/32/64 B na interakcję daje 0,512/1,024/2,048 GB. Przy hipotetycznych 100 GB/s oznacza dolne granice 5,12/10,24/20,48 ms tylko dla transferu. Nie są to przewidywane parametry procesora NOVA.

### 6.3. Gdzie można zyskać, a gdzie stracić

| Obszar | Szansa | Ryzyko |
|---|---|---|
| Instrukcje | Mały dekoder i kompaktowe formaty | Więcej instrukcji na wynik |
| Pamięć | Lokalność i niejawne relacje | Metadane, nieregularny dostęp, konflikty |
| Równoległość | Niezależne transformacje i interakcje | Synchronizacja i nierównowaga |
| Energia | Ograniczenie ruchu danych | Narzut sterowania i monitorowania |
| Arytmetyka | Dopasowane jednostki i precyzja | Koszt emulacji liczbowej w czystym REL |
| Skalowanie | Lokalny podział stanu | Komunikacja i aktualizacja zależności |
| Poprawność | Jawne kontrakty i niezmienniki | Koszt ich sprawdzania i błędy przybliżeń |
| Kompilacja | Wspólny format problemu | Złożony kompilator i fallbacki |

## 7. REL-URF: uniwersalny format jako pierwszy sweet spot

Źródło: [URF.md](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/URF.md).

URF (Universal Relational Format) miałby unifikować logiczną reprezentację różnych problemów bez wymuszania identycznego układu fizycznego pamięci. Istotna idea: relacje mogą być jawne, niejawne, generowane, przestrzenne, tensorowe, hierarchiczne lub zdarzeniowe; kategorie te mogą się nakładać. Nie wszystko musi być obiektem w jawnym grafie.

### 7.1. Kandydat schematu logicznego

| Element | Funkcja |
|---|---|
| Type | Typ bool/int/float/complex/ref/tuple/vector/tensor; precyzja i reguły błędów |
| Space | Przestrzeń indeksów/obiektów, tożsamość, ważność, partycja |
| Field | Typowany stan na przestrzeni; poziom czasu, własność, dostęp |
| Relation | Krotki dowolnej zadeklarowanej arności, wagi, etykiety, wielokrotność |
| Operator | Typowany kernel, wejścia, wyjścia, efekty i ograniczenia zasobów |
| Schedule | Kolejność, zależności, snapshot, konflikty, redukcje, zdarzenia |
| Layout | Plan rozmieszczenia: dense, CSR, COO, SoA, tiles, implicit strides |
| Metadata | Wersja, jednostki, tolerancje, źródła, model numeryczny i hashe wejść |

Rozdzielić logiczny IR, plan układu fizycznego i ISA. Tekst/JSON może być wygodny do prototypowania; sprzęt używałby zwartych deskryptorów i buforów binarnych, a nie parsera JSON. Koszt generowania relacji, wyszukiwania sąsiadów i konwersji formatów musi być jawny. Opaque native kernels są oznaczonym fallbackiem, nie dowodem natywnego pokrycia.

### 7.2. Wzorzec wykonania

Dla stanu S, dziedziny relacji D_i, operatora K i reduktora R_i:

$$ S'_i = \mathcal{R}_i(\{\mathcal{K}(S,r): r\in D_i\}) $$

To wzorzec obliczeniowy, nie prawo fizyczne ani kompletna definicja dowolnego algorytmu. Konieczne są również sterowanie, alokacja, iteracja, mutacja topologii i określone źródła losowości. Dla arytmetyki zmiennoprzecinkowej kolejność redukcji ma znaczenie; należy zdefiniować deterministyczność i tolerancje.

Sześć rodzin operacji (nie zamienniki sześciu opcode'ów ASM-002):

```text
SELECT / ITERATE   określ i enumeruj dziedzinę
GATHER             pobierz powiązane dane
APPLY              wykonaj typowany operator
REDUCE             połącz rezultaty
COMMIT             zatwierdź stan według reguł
CONTROL            steruj iteracją, zdarzeniami i synchronizacją
```

Przykłady składni poglądowej, niewykonywalnej w istniejącym REL:

```text
# Macierz: C[i,j] = sum_k A[i,k] * B[k,j]
SELECT domain(i,j,k)
GATHER A[i,k], B[k,j]
APPLY multiply
REDUCE k USING sum
COMMIT C[i,j]

# Dynamika molekularna: osobno siła i integracja
SELECT neighbor_pairs WITHIN cutoff
GATHER position[i], position[j]
APPLY pair_force
REDUCE endpoint USING vector_sum
COMMIT force
CONTROL integrator_step(dt)

# Graf: krok BFS
SELECT edges FROM frontier
GATHER source, target
APPLY reachable
REDUCE target USING or
COMMIT next_frontier_excluding_visited

# Kwantowy rzadki operator
SELECT nonzero(H[i,j])
GATHER H[i,j], psi[j]
APPLY complex_multiply
REDUCE j USING sum
COMMIT result[i]
```

### 7.3. Kandydat architektury URF

```mermaid
flowchart TD
  A[Model i deskryptor URF] --> B[Generator dziedziny]
  B --> C[Gather / traversal / addressing]
  C --> D[Operatory numeryczne i logiczne]
  D --> E[Redukcja i commit]
  E --> F[Stan lokalny / pamięć]
  F --> C
  G[Control / events / sync] --> B
  G --> E
```

Generator dziedziny może być najistotniejszym elementem: enumeruje indeksy regularne, krawędzie rzadkie, sąsiadów przestrzennych i zdarzenia. W trybie dense nie należy zapisywać zbędnych indeksów relacji; w trybie sparse nie należy skanować zbędnych zer, gdy pozwala na to semantyka; w trybie event nie należy bez powodu skanować całego stanu. Należy porównać wspólny pipeline z kilkoma wyspecjalizowanymi silnikami.

### 7.4. Hipoteza około 80% pokrycia

„80%” nie jest prognozą ani uniwersalną miarą wszystkich problemów. To cel eksperymentalny wymagający ustalonego manifestu i różnych metryk. Poprzednio zaproponowano:

- H-U1: co najmniej 20 z 24 zamrożonych kategorii (83,3%) spełnia testy zgodności semantycznej bez nowych prymitywów dziedzinowych i ukrytych obliczeń hosta.
- H-U2: co najmniej 20 z 24 kategorii osiąga czas end-to-end nie gorszy niż 1,25x silnego baseline przy dopasowanej klasie zasobów i jakości.
- H-U3: co najmniej trzy zamrożone kategorie osiągają 2x przyspieszenie całego zadania lub zużywają najwyżej połowę energii przy dopasowanych warunkach.

To trzy niezależne, wymagające hipotezy. Wprowadzić także metrykę udziału czasu programu pokrytego mechanizmem i osobno koszt integracji. Nie liczyć fallbacku CPU/GPU jako natywnego pokrycia. Progi i manifest wymagają zatwierdzenia przed wynikami; benchmarki nie mogą być dobierane post hoc.

## 8. Dlaczego URF jeszcze nie jest przełomem

URF łączy pomysły znane z grafowej algebry liniowej, IR kompilatorów, przetwarzania tensorów, modelu dataflow, lokalności danych i akceleratorów. Nawet sukces URF może oznaczać wyłącznie użyteczny format lub kolejną architekturę hybrydową.

Kluczowa zmiana dyskusji: **zamiast pytać tylko jak wykonywać dany program szybciej, zapytać, które informacje i operacje w ogóle są konieczne do uzyskania określonego wyniku.** To także nie jest nowe samo w sobie; istnieją obliczenia przyrostowe, quotienting, abstract interpretation, model order reduction, coarse-graining i adaptacyjne metody numeryczne. Szansa badawcza polega na sprawdzeniu wspólnego, niewielkiego kontraktu wykonawczego i mechanizmu jego realizacji sprzętowej, który daje zyski po policzeniu wszystkich kosztów.

## 9. REL-O: observable-directed relational execution

Źródło: [OBSERVABLE_EXECUTION.md](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/OBSERVABLE_EXECUTION.md).

REL-O jest roboczą nazwą potencjalnej kolejnej ewolucji. Nie chodzi o uznanie, że komputer może odgadnąć „znaczenie” dowolnego wyniku. Chodzi o jawny, formalny kontrakt: co użytkownik chce obserwować, na jak długo, dla jakich wejść, przy jakiej dokładności i z jakimi niezmiennikami.

### 9.1. Trzy komplementarne mechanizmy

| Mechanizm | Funkcja | Ograniczenie |
|---|---|---|
| REL-DELTA | Wykonuj konsekwencje zmian, wykorzystuj poprawny poprzedni stan | Zmiana może propagować się globalnie; indeksy i cache kosztują |
| REL-QUOTIENT | Łącz stany nierozróżnialne dla określonych obserwacji i przyszłych wejść | Redukcja nie musi istnieć ani być tania do odkrycia |
| REL-REFINE | Adaptuj rozdzielczość i precyzję do wymaganego wyniku | Konieczne granice błędu i odzyskanie lub rekonstrukcja informacji |

Mechanizmy mogą współpracować, lecz testować je również oddzielnie. Nie utożsamiać przybliżonej bliskości z relacją równoważności: bliskość przy zadanej tolerancji nie jest ogólnie przechodnia.

### 9.2. Formalny kontrakt zadania

Proponowana funkcja:

$$ \operatorname{RESOLVE}(S,T,A,Q,H,\varepsilon,I,M) $$

- S — dopuszczalne stany początkowe.
- T — reguły ewolucji (w tym interwencje).
- A — dozwolone wejścia i sekwencje interwencji.
- Q — obserwowane wyjście lub zestaw wyjść.
- H — horyzont wykonania.
- ε — dozwolony błąd.
- I — wymagane niezmienniki.
- M — metryka poprawności/błędu (np. norma, rozkład, exact equality).

Zadanie: wybrać reprezentację R i zredukowaną dynamikę U spośród dopuszczalnych i zweryfikowanych kandydatów:

$$ \min_{R,U} C(R,U) $$

przy zachowaniu kontraktu obserwacji dla wszystkich dopuszczalnych stanów i wejść, nie tylko dla jednego wykonanego przykładu.

Przypadek dokładny deterministyczny: dla stanów x,y, jeśli `R(x)=R(y)`, wymagamy identycznych obserwacji w zadanym horyzoncie przy każdej dopuszczalnej sekwencji wejść. Warunek wystarczający dla trwałego ilorazu: istnieją q i U_a takie, że `Q=q∘R` oraz `R∘T_a=U_a∘R` dla dopuszczalnych a i stanów, z zachowaniem wymaganych niezmienników. Wtedy obserwację można wyznaczać z reprezentacji zredukowanej. Dla skończonego horyzontu reprezentacja może zależeć od pozostałego czasu. Dla układów stochastycznych należy zdefiniować odpowiednie obserwacje rozkładów i warunki zgodności; dla kwantowych — poprawne operatory i reprezentacje zespolone.

Przypadek przybliżony wymaga kontroli błędu skumulowanego, nie tylko chwilowego. Rozdzielać dowiedzioną granicę błędu, oszacowanie i błąd empiryczny. W przypadku braku kontraktu nie obiecywać gwarancji.

### 9.3. Koszt redukcji

```text
C_total = C_discover + C_validate + C_convert + C_execute
        + C_monitor + C_invalidate + C_recover + C_output
```

Czas, energia, pamięć i jakość są osobnymi metrykami; nie sumować ich bez jawnej funkcji celu. Nie traktować analizy lub certyfikatów jako bezkosztowych. RESOLVE wybiera z ograniczonego katalogu poprawnych transformacji, nie jest wszechwiedzącym optymalizatorem. W przypadku braku tańszego potwierdzonego wariantu uruchamia oryginalną metodę albo sygnalizuje jawnie brak obsługi/błąd.

### 9.4. Przykład: środek masy

Dla izolowanego układu cząstek o stałych masach, w mechanice Newtona, przy braku wypadkowej siły zewnętrznej i zachowaniu pędu:

$$ M=\sum_i m_i,\qquad R=\frac{\sum_i m_i r_i}{M},\qquad V=\frac{\sum_i m_i v_i}{M} $$

$$ R(t+\Delta t)=R(t)+V\Delta t,\qquad V(t+\Delta t)=V(t) $$

Jeżeli interesuje nas wyłącznie środek masy, nie musimy śledzić każdego oddziaływania wewnętrznego. Agregacja początkowa ma koszt O(N), a późniejsza ewolucja tego obserwowalnego stanu może być O(1) na krok. Przy jednolitym znanym polu przyspieszeń można odpowiednio uwzględnić przyspieszenie całego układu. To znana redukcja fizyczna, nie odkrycie REL.

Kontrprzykład: jeżeli interesują nas położenia poszczególnych cząstek, energia wewnętrzna lub działają niejednorodne siły zewnętrzne, sama masa, środek masy i prędkość zwykle nie wystarczą. Dwa układy o takim samym aktualnym obserwowalnym wyjściu mogą mieć różne przyszłe wyjścia. Chwilowe dopasowanie nie wystarcza do bezpiecznej redukcji.

### 9.5. Refinement i utrata informacji

Nie można odzyskać dowolnie utraconych mikrostanów na podstawie niewystarczającej reprezentacji. Możliwe strategie: przechowywanie checkpointu, replay zdarzeń, przechowywanie dopuszczalnego zbioru stanów, zweryfikowana rekonstrukcja statystyczna, równoległa reprezentacja szczegółowa w wybranych obszarach. Każda strategia ma koszt i inne gwarancje. Zmiana obserwacji, horyzontu lub wejść może unieważnić wcześniej wybraną redukcję.

### 9.6. Hipotetyczny zysk

Jeśli eliminujemy część d kosztu pierwotnego wykonania i dodajemy narzut h, uproszczony scenariusz daje `speedup = 1/(1-d+h)`. Przy d=0,95 i h=0,03 jest to 12,5x. To wyłącznie arytmetyczny przykład; nie wiadomo, czy da się uzyskać takie wartości w realistycznym benchmarku, szczególnie względem zoptymalizowanej metody wykorzystującej tę samą redukcję.

## 10. Resolution Engine — potencjalna nowa funkcja sprzętowa

```mermaid
flowchart TD
  A[Problem + kontrakt obserwacji] --> B[Resolution Engine]
  B --> C[Zależności i aktywne obszary]
  B --> D[Równoważność / katalog transformacji]
  B --> E[Warunki i granice błędu]
  C --> F[Wybór reprezentacji i planu]
  D --> F
  E --> F
  F --> G[Silnik relacyjny i numeryczny]
  G --> H[Wynik + status poprawności]
  G --> I[Monitoring i invalidation]
  I --> B
```

Możliwe bloki sprzętowe: indeks zależności, cache certyfikatów/warunków, tagi ważności reprezentacji, jednostka obsługi zdarzeń, lokalne partycje stanu, jednostki gather/scatter/reduce, mechanizm wyboru wariantu i fallback. Nie należy przenosić ogólnego automatycznego dowodzenia twierdzeń do sprzętu przed wykazaniem sensu. Rozsądny podział: trudne wyszukiwanie i dowodzenie offline w kompilatorze; ograniczone sprawdzanie warunków i invalidation w runtime; sprzęt dopiero dla mechanizmów o udokumentowanym profilu kosztów.

Potencjalna innowacja wymagałaby wykazania, że ten sam mały mechanizm rzeczywiście pozwala bezpiecznie odkrywać lub stosować użyteczne redukcje w różnych dziedzinach i że nie jest tylko drogą nakładką na istniejące algorytmy. Sama architektura blokowa nie jest dowodem nowości.

## 11. Konkurencja i literatura do audytu

Poniższe odnośniki są kolejką badawczą zebraną w dotychczasowej dyskusji, nie kompletnym przeglądem literatury ani opinią o pierwszeństwie. Przed wykorzystaniem w publikacji sprawdzić aktualność linków, DOI, wersje, zakres odczytu i konkretne twierdzenia. Nie deklarować, że dana kombinacja jest nowa, zanim zostanie wykonany audyt prior art.

| Obszar | Źródła i punkty odniesienia |
|---|---|
| Grafowa algebra liniowa | [GraphBLAS](https://graphblas.org/) |
| IR i obliczenia strukturalne | [MLIR Linalg](https://mlir.llvm.org/docs/Dialects/Linalg/), [MLIR SparseTensor](https://mlir.llvm.org/docs/Dialects/SparseTensorOps/) |
| Kompilacja tensorów | [TACO](https://tensor-compiler.org/) |
| Lokalność i zależności | [Legion](https://legion.stanford.edu/), [Kokkos](https://kokkos.org/) |
| Grafowe procesory | [Graphicionado](https://doi.org/10.1109/MICRO.2016.7783759), GRIP |
| Dynamika molekularna | Anton 3, [LAMMPS](https://docs.lammps.org/), [OpenMM](https://docs.openmm.org/) |
| Transport i QCD | [Geant4](https://geant4.web.cern.ch/), [QUDA](https://lattice.github.io/quda/) |
| Klasyczna ISA | [RISC-V](https://docs.riscv.org/) |
| Granice przepustowości | [Roofline model](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html) |
| Obliczenia różnicowe | [Differential dataflow](https://www.microsoft.com/en-us/research/publication/differential-dataflow/) |
| Obliczenia przyrostowe | Self-adjusting computation, incremental view maintenance, dynamic algorithms |
| Równoważność i rewriting | [egglog](https://doi.org/10.1145/3591239), e-graphs, bisimulation, automata minimization, partition refinement |
| Redukcja reprezentacji | Abstract interpretation, Markov state lumping, model reduction, sufficient statistics, program slicing |
| Adaptacja do wyniku | Goal-oriented adaptivity, a posteriori error estimation, adaptive mesh refinement, AdResS i coarse-graining |
| Sprzęt | Dataflow architectures, spatial accelerators, near-memory processing, event-driven systems |

Dla każdego źródła zapisać: jaki problem rozwiązuje, założenia, jaką część REL-O już realizuje, ograniczenia i możliwy test rozróżniający. Kluczowe pytanie: czy zysk pozostaje po porównaniu z baseline używającym **tej samej redukcji**, a nie naiwnym pełnym obliczeniem?

## 12. Proponowany plan eksperymentów

Poniżej trzy równoległe ścieżki, które należy traktować jako kandydat do uzgodnienia, nie zastępstwo obecnego roadmapu NOVA. Najpierw dowody semantyczne i profile kosztów, dopiero później decyzja o sprzęcie. Przed każdym eksperymentem zamrozić przewidywanie, wejścia, kryteria zaliczenia, porównania i warunki obalenia.

### A. Rdzeń / sprzęt

1. Odtworzyć ASM-002 i niezależnie zweryfikować format REL1, stany błędów, limity, rejestr R0, read-before-write, HALT, natural exhaustion i idempotencję stanów końcowych.
2. Zbudować niezależny ścisły RTL, bez nowych opcode'ów; porównywać canonical state z C po każdym kroku. Sprawdzić reset, błędy, zakresy, zachowanie budżetu i liczniki.
3. Synteza generic Yosys; raport FF/mux, pamięć, mapping, cykle. Nie utożsamiać liczby komórek z liczbą tranzystorów.
4. Zmierzyć rzeczywistą liczbę cykli i transferów; porównać warianty pamięci i kompaktowego ISA, po udowodnieniu zgodności.
5. Dopiero po wykazaniu użyteczności: hybrydowy silnik numeryczny, bankowanie, równoległość i projekt fizyczny dla określonego PDK.

### B. URF / uniwersalność

1. Zamrozić minimalny profil: przestrzenie indeksów, dense/CSR/affine, bool/u32/f64, gather/apply/reduce/snapshot, jawna kolejność i reguły błędów. Odrzucać nieobsługiwane cechy, bez cichych callbacków.
2. Zbudować wykonywalny model referencyjny i walidator deskryptorów. Niezależne implementacje dla BFS, stencil, GEMM i pair force.
3. Dodać jeden przykład relacji wieloargumentowej, mutacji topologii i zdarzenia dopiero po przejściu bazowych testów.
4. Zamrozić manifest docelowych klas, wejścia held-out i silne baseline; policzyć wszystkie koszty konwersji, kompilacji, pamięci i transferu.
5. Zmapować jeden udokumentowany pipeline na RTL, porównać z konwencjonalną implementacją tego samego algorytmu. Nie deklarować 80% na podstawie pierwszych czterech zadań.

### C. REL-O / główna hipoteza ewolucyjna

| ID robocze | Eksperyment | Kryterium | Negatywna kontrola |
|---|---|---|---|
| O1 | Skończone automaty | Partycje obserwacyjne zgodne z brute-force dla wszystkich dozwolonych wejść i horyzontów; porównanie ze standardowym partition refinement | Stany o równym obecnym wyjściu i różnych przyszłych wyjściach |
| O2 | Środek masy N ciał | Dokładne racjonalne porównania z modelem referencyjnym; poprawne rozpoznanie dozwolonego pola | Niejednorodne siły, obserwacja wewnętrzna |
| O3 | Dyfuzja ciepła / stencil | Zachowanie tolerancji w całym horyzoncie; porównanie z dobrze zoptymalizowaną metodą adaptacyjną | Impulsy, lokalne skrajności, błąd skumulowany |
| O4 | Dynamiczny graf | Porównanie pełnego recompute, aktualizacji przyrostowej, quotient i kombinacji; koszt invalidation | Aktualizacja krawędzi zmieniająca globalną osiągalność |
| O5 | Sieć reakcji stochastycznych / MD | Poprawność obserwacji rozkładu lub jawnie uzasadnionych przybliżeń fizycznych | Rzadkie zdarzenia i zmiana warunków poza kontraktem |

**O1 jest rekomendowanym pierwszym eksperymentem REL-O**, ponieważ pozwala testować semantykę niezależnie od fizyki, sprzętu i błędów zmiennoprzecinkowych. Użyć standardowego partition refinement jako silnego baseline. Mierzyć koszt budowy partycji, rozmiar stanu, koszt zapytania i próg amortyzacji. Dopiero następnie O2–O5 i integracja z URF.

Proponowany minimalny wynik O1: zbiór testowy deterministycznych automatów z wejściami, wyjściami i skończonym horyzontem; konstrukcja partycji przez iteracyjne uwzględnianie sygnatur następników; niezależna enumeracja możliwych śladów; porównanie partycji, liczba klas, liczba błędnych połączeń (oczekiwane zero), czas/koszt oraz przypadki bez żadnej redukcji. W przypadku modeli pełnoobserwowalnych oczekuje się braku możliwości łączenia różnych stanów. Nie nazywać tego nowym algorytmem bez audytu istniejących metod.

## 13. Jak mierzyć sukces i kiedy porzucić hipotezę

Każdy wynik musi rozdzielać: zgodność semantyczną, praktyczną wydajność, nowość naukową, wykonalność sprzętową i jakość fizycznego modelu. Jedno nie implikuje drugiego.

Metryki: błąd obserwacji (maksymalny, rozkład, odpowiednia norma), zachowane niezmienniki, liczba operacji i transferowanych bajtów, pamięć, czas setup i runtime, latency/throughput, czas kompilacji i walidacji, koszt invalidation/recovery, częstotliwość fallbacków, energia do rozwiązania przy odpowiedniej metodologii, area/timing dla układu, odsetek pokrycia kategorii i czasu programu, break-even przy powtórzeniach.

Warunki negatywne:

- R nie zachowuje kontraktu obserwacji dla dopuszczalnych stanów lub wejść.
- Błąd przekracza ε, niezmiennik zostaje naruszony, albo rzadkie zdarzenie zostaje utracone w niedopuszczalny sposób.
- Koszt analizy, konwersji, certyfikacji i odzyskiwania znosi korzyści.
- Porównanie z silnym baseline stosującym tę samą redukcję usuwa przewagę.
- Uniwersalny format wymaga ciągłego dodawania specjalnych prymitywów dla każdej domeny.
- Hardware jest zdominowany przez inne architektury przy dopasowanej jakości, technologii i zasobach.

Wynik negatywny jest wartościowy. Możliwe rezultaty: użyteczny IR bez przewagi sprzętowej; wyspecjalizowany akcelerator bez szerokiej uniwersalności; silnik redukcji programowej bez własnego procesora; albo brak uzasadnienia dalszego rozwoju danego wariantu. Nie optymalizować benchmarków po to, aby zawsze potwierdzić hipotezę.

## 14. Status zapisanych prac i zasady repozytorium

Stan odnotowany po ostatniej omawianej iteracji (nie ponowne sprawdzenie bieżącego zdalnego stanu): gałąź `research/rel-processor`, cztery commity względem wskazanej bazy main, bez merge i bez nowego wydania.

| Plik | Zakres |
|---|---|
| [README.md](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/README.md) | Architektury, zastosowania, koszty i roadmapa sprzętowa |
| [cost_model.py](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/cost_model.py) | Analityczne scenariusze kosztów i testy jednostkowe; nie uruchomione podczas tej dyskusji |
| [URF.md](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/URF.md) | Kandydat formatu i hipotezy pokrycia |
| [OBSERVABLE_EXECUTION.md](https://github.com/clickbytes/NOVA/blob/research/rel-processor/research/rel-processor/OBSERVABLE_EXECUTION.md) | REL-O, warunki formalne, falsyfikacja i eksperymenty |

| Obszar | Stan |
|---|---|
| REL-ASM | Istniejący prototyp i raportowane wyniki skończonej kampanii testowej; niezależne odtworzenie w nowym wątku nie zostało wykonane |
| Koncepcja procesora | Dokumentacja robocza |
| Implementacja nowego RTL | 0% według odnotowanego stanu |
| URF | Dokumentacja; wykonywalny prototyp 0% |
| REL-O | Dokumentacja; implementacja 0% |
| Niezależna walidacja nowych hipotez | 0% |
| PPA / fizyczny procesor | Brak |

Nie wyznaczono zatwierdzonego wspólnego procentu ukończenia całej nowej ścieżki. Dopiero po zatwierdzeniu stałego roadmapu raportować osobno procent implementacji i zaliczonych bramek walidacji. Nie liczyć napisania dokumentacji jako implementacji.

Zasady: pracować w osobnej gałęzi; zachować oryginalną semantykę ASM-002, nie zmieniać głównej hipotezy ani generowanych plików bez właściwej procedury; odczytać AGENTS.md i build/BRIEF.md przed pracą; rezerwować identyfikatory centralne na właściwej gałęzi wersji przed tworzeniem rekordów; prowadzić osobne zapisy hipotez, źródeł, wyników, decyzji i zadań; dowody append-only, nigdy nie przepisywać twierdzeń pod wyniki. Weryfikacja `python build.py --check` i `python build.py --test` zgodnie z regułami repozytorium. Nie integrować research bezpośrednio do main. Ten dokument nie ustanawia nowej wersji, nie zmienia GitHuba i nie potwierdza testów, których nie wykonano.

## 15. Handoff dla następnego agenta badawczego

```text
KONTEKST:
Rozwijasz NOVA / REL na istniejącej gałęzi research/rel-processor.
Nie budujesz kolejnego ogólnego frameworka tylko dla samej unifikacji.
Badasz, czy zależny od obserwacji kontrakt wykonania pozwala ograniczyć
koszt obliczeń przy zachowaniu poprawności i czy daje się go przełożyć
na małą architekturę programowo-sprzętową.

ZACHOWAJ:
- ASM-002 jako niezależną referencję sześciu instrukcji.
- URF jako hipotezę wspólnego formatu, a nie ustalony ISA.
- REL-O jako kandydat ewolucji, nie zatwierdzony pivot głównego projektu.
- REL-DELTA, REL-QUOTIENT i REL-REFINE jako oddzielnie testowalne mechanizmy.
- Wszystkie wcześniejsze otwarte pytania i wyniki negatywne.

NAJBLIŻSZE ZADANIE:
1. Przeczytaj AGENTS.md, build/BRIEF.md oraz cztery pliki gałęzi research.
2. Zweryfikuj bazowy commit i aktualny stan gałęzi; nie nadpisuj cudzych zmian.
3. Zdefiniuj dokładny protokół O1 i zamroź kryteria przed wynikami.
4. Zbadaj prior art: automata minimization, bisimulation, partition refinement,
   abstract interpretation i observable equivalence.
5. Zaimplementuj mały niezależny model oraz brute-force oracle.
6. Uruchom testy pozytywne i negatywne; mierz wszystkie koszty.
7. Sprawdź standardowy algorytm porównawczy, nie tylko naiwne wykonanie.
8. Zapisz wyniki, ograniczenia, komendy, seed, wejścia i wersje narzędzi.
9. Oceń, czy mechanizm ma sens w O2 i O3, oraz czy jest powód do mapowania RTL.
10. Nie merguj do main; nie ogłaszaj nowości ani przewagi bez dowodów.

RAPORTUJ W KAŻDEJ ITERACJI:
- Co działa i jakie testy naprawdę wykonano.
- Co nie działa, jakie wyniki obalono i gdzie są luki.
- Zmiany w hipotezie (propozycja vs zaakceptowana decyzja).
- Koszt implementacji, koszt walidacji i porównania z baseline.
- Stan względem uzgodnionego, stałego roadmapu, jeśli już zatwierdzony.
- Jeden kolejny mierzalny krok i powód jego wyboru.
```

## 16. Konkluzja

NOVA zaczęła od minimalnego języka relacyjnego. Następny krok mógłby prowadzić przez własny ISA i RTL do uniwersalnego formatu obliczeniowego. Jednak samo zjednoczenie grafów, tensorów i zdarzeń nie jest wystarczającym uzasadnieniem budowy nowego procesora. Bardziej fundamentalna hipoteza dotyczy **reprezentacji wystarczającej dla wyniku oraz kontrolowanej eliminacji zbędnych obliczeń**.

Najbardziej wartościowy eksperyment nie polega na pokazaniu, że REL potrafi obliczyć to samo co istniejący komputer. Polega na ustaleniu, czy wspólny mechanizm potrafi wykonać mniej pracy przy zachowaniu określonego rezultatu, czy koszt znalezienia i utrzymania tej redukcji jest opłacalny i czy realizacja sprzętowa daje dodatkową przewagę.

Na dziś jest to otwarte pytanie badawcze. Nie ma jeszcze dowodu przełomu, uniwersalnego formatu obsługującego 80% problemów, nowej teorii fizycznej ani pomiarów wydajności własnego procesora. Wartość projektu zależy od kolejnych falsyfikowalnych eksperymentów, a nie od rozbudowy samej wizji.
