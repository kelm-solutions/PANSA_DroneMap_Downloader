# PANSA DroneMap Downloader v1.3

Wtyczka do systemu QGIS umożliwiająca zautomatyzowane pobieranie stref przestrzeni powietrznej oraz stref geograficznych UAS (dla bezzałogowych statków powietrznych) bezpośrednio z oficjalnych interfejsów serwerowych PAŻP (`api.dronemap.pansa.pl`).

## Funkcjonalności
- Pobieranie struktur z podziałem hierarchicznym i zaawansowanym grupowaniem.
- Selektywne filtrowanie wysokości do zadanego progu w metrach AGL.
- Ograniczanie zasięgu na podstawie warstwy buforowej/maski lotów.
- Dynamiczne etykietowanie stref i definiowanie kontrastowych podświetleń.
- Zapis do pliku .gpgk (GeoPackage)

## Wymagania dotyczące bibliotek Pythona

Wtyczka do poprawnego działania wymaga zestawu standardowych bibliotek. W środowiskach Windows i OS X instalatory QGIS dostarczają je domyślnie. W niektórych dystrybucjach Linux konieczna może być ich manualna weryfikacja.

Przed uruchomieniem wtyczki upewnij się, że w środowisku interpreterów Pythona QGIS zainstalowane są pakiety:
1. **`requests`** (odpowiedzialna za autoryzację tokenów Bearer oraz przesyłanie żądań HTTP/KML)
2. **`urllib3`** (zarządzanie połączeniami sieciowymi i ignorowanie ostrzeżeń SSL serwerów testowych)
Dla Linux Ubuntu wykonaj "sudo apt-get install python3-requests python3-urllib3"

### Jak zainstalować brakujące zależności?

#### System Windows (QGIS OsGeo4W Shell)
Otwórz powłokę `OSGeo4W Shell` jako administrator i wykonaj:
```bash
pip install requests urllib3
```

### ---------- ENG ----------- ###
# PANSA DroneMap Downloader v1.3

A QGIS plugin enabling automated downloading of airspace structures and UAS (Unmanned Aircraft Systems) geographical zones directly from the official PANSA server interfaces (`api.dronemap.pansa.pl`).

## Features
- Downloading structures with hierarchical division and advanced grouping.
- Selective altitude filtering up to a specified threshold in meters AGL.
- Limiting coverage based on a buffer layer/flight mask.
- Dynamic zone labeling and defining high-contrast highlights.
- File saving to .gpgk (GeoPackage)

## Python Library Requirements

The plugin requires a set of standard libraries to function correctly. In Windows and OS X environments, QGIS installers provide them by default. In some Linux distributions, manual verification may be necessary.

Before running the plugin, ensure that the following packages are installed in the QGIS Python interpreter environment:
1. **`requests`** (responsible for Bearer token authorization and sending HTTP/KML requests)
2. **`urllib3`** (managing network connections and ignoring SSL warnings from test servers)
For Ubuntu Linux, run: "sudo apt-get install python3-requests python3-urllib3"

### How to install missing dependencies?

#### Windows System (QGIS OsGeo4W Shell)
Open the `OSGeo4W Shell` as an administrator and run:
```bash
pip install requests urllib3
```