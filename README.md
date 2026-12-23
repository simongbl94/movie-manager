# Movie Manager Website

Die fertige Website liegt in `public/`. Öffne `public/index.html` per Doppelklick im Browser. Alle Bilder, Icons, Styles und Interaktionen werden lokal geladen. Für die Vorschau und das Hosting brauchst du weder ein Konto noch einen API-Schlüssel für Filmdaten.

## Änderungen vornehmen

| Was möchtest du ändern? | Datei oder Ordner |
| --- | --- |
| Überschriften, Beschreibungen, Navigation und Bildbeschreibungen | `src/locales/de.json` und `src/locales/en-GB.json` |
| Bewertungen aus dem deutschen App Store | `src/reviews.json` |
| Presseartikel für beide Sprachen | `src/press.json` |
| App Store, Datenschutz, Support, Kontakt und endgültige Webadresse | `src/links.json` |
| Grundfarben, Abstände, Schrift, Gerätegrößen und Breakpoints | `public/styles.css` |
| Screenshotwechsel, mobiles Menü und Bewegung beim Scrollen | `public/app.js` |
| Reihenfolge und Aufbau der Abschnitte | `src/templates/index.html` |
| Geräte, Icons und wiederverwendbare HTML-Elemente | `scripts/build.py` |
| Veröffentlichte Kontaktdaten und Rechtstexte | `public/de/impressum.html`, `public/de/datenschutz.html`, `public/en/legal-notice.html`, `public/en/privacy.html` |
| Screenshots, App-Icon, Store-Badge und Vorschaubild | `public/assets/` |

**Texte bearbeiten.** Ändere beispielsweise `discover.body` in `de.json`, speichere die Datei und führe im Projektordner den folgenden Befehl aus. Er erzeugt beide Startseiten mit Python 3. Zusätzliche Pakete werden dafür nicht benötigt.

```sh
python3 scripts/build.py
```

Lade die Seite anschließend im Browser neu. Änderungen an CSS, JavaScript, Impressum und vorhandenen Bilddateien sind bereits nach einem Neuladen sichtbar.

**Farben und Bewegung.** Am Anfang von `styles.css` findest du die Grundwerte. `--bg` bestimmt den Seitenhintergrund, `--blue` die Akzentfarbe, `--section` die vertikalen Abstände. Der Verlauf im Claim steht unter `h1 span:last-child`. `--motion` steuert die Einblendzeit im Einstieg. Die dezente Gerätebewegung liegt in `updateScroll()` in `app.js`. Bei aktivierter Betriebssystemoption für reduzierte Bewegung entfallen diese Effekte.

**Screenshots und Bezels austauschen.** Die PNG-Originale liegen im Projektstamm. `iphone.png`, `ipad.png` und `iphone-duo-landscape.png` liefern die Geräterahmen. Für eine künftige Hochformat-Aufnahme des Duo-Außendisplays ist `iphone-duo-outer-display.png` vorgesehen. Benenne neue Bildschirmaufnahmen passend zum Gerät mit `iphone-`, `ipad-` oder `iphone-duo-` am Anfang des Dateinamens. Das Bildskript setzt sie in die transparente Displayöffnung und erzeugt pro Ansicht zwei WebP-Größen für die Website.

Nach Änderungen an den PNGs führe im Projektordner mit einer Python-Umgebung mit Pillow die folgenden Befehle aus:

```sh
python3 scripts/prepare_screens.py
python3 scripts/build.py
```

Das ZIP enthält die vier Originalrahmen und die fertig gerahmten WebP-Bilder. Zum erneuten Einpassen kannst du die gewünschten Screenshot-PNGs aus deinem Projekt neben die Rahmen legen.

Die fertigen Gerätebilder liegen in `public/assets/screens/de/` und `public/assets/screens/en/`. Die Einträge unter `choices` und `alt` in der Sprachdatei steuern Bildauswahl und Bildbeschreibungen. Unter `library.ipad` und `library.iphone` legst du die beiden festen Mediathek-Ansichten fest.

**Bewertungen manuell aktualisieren.** Öffne den [deutschen App Store](https://apps.apple.com/de/app/movie-manager/id6775879799) und übertrage den angezeigten Durchschnitt (`average`, mit Dezimalpunkt), die Gesamtzahl aller Sternebewertungen (`count`) und den Stand (`asOf`, JJJJ-MM-TT) in `src/reviews.json`. Auch Bewertungen ohne Text zählen mit. Für eine neue Rezension kopierst du unter `reviews` einen Eintrag und änderst den öffentlichen Namen, das Datum, die Sterne (1 bis 5), den deutschen Text und die britische Übersetzung. Markiere Auslassungen mit […]. Die Reihenfolge in der Datei entspricht der Anzeige. Baue beide Startseiten anschließend mit `python3 scripts/build.py` neu. Es gibt keinen automatischen Abruf bei Apple.

**Presseartikel ergänzen.** Kopiere in `src/press.json` einen Eintrag und passe die Quelle (`publication`), den Link (`url`) und die beiden Kartentitel (`de` und `en-GB`) an. Speichere das Social-Vorschaubild des Artikels (`og:image`) in `public/assets/press/` und trage den Dateinamen unter `image` ein. Für quadratische App-Icons setzt du zusätzlich `"icon": true`. Beide Sprachversionen verwenden dieselbe lokale Bilddatei. Die Reihenfolge der Einträge bestimmt die Reihenfolge der Karten vor dem Downloadbereich. Die Beschriftungen stehen unter `press` in den Sprachdateien.

**Deutsch und Englisch (UK).** Die deutsche Startseite liegt in `public/de/index.html`, die englische in `public/en/index.html`. Der normale Build erzeugt beide. Die Datei `public/index.html` öffnet bei deutscher Browsersprache `/de/` und bei allen anderen Sprachen `/en/`. Ohne JavaScript öffnet sich die deutsche Startseite. Direkte Links zu einer Sprachversion haben Vorrang. Beim Veröffentlichen erzeugt GitHub Pages mit `--legacy-redirects` auch Weiterleitungen für die bisherigen Adressen von Impressum, Datenschutz und Pressekit. Mit `--locale de` oder `--locale en-GB` lässt sich auch eine einzelne Startseite neu erzeugen. Das Pressekit und die Rechtstexte sind eigenständige HTML-Dateien im jeweiligen Sprachverzeichnis. Die Flaggen im Footer und im kompakten Menü der Startseite führen direkt zur gewählten Sprachversion.

**Englische Screenshots.** Lege die PNGs mit demselben Bildnamen und dem Zusatz `-en` im Ordner `Resources/EN Screenshots` neben dem Repository ab (z. B. `iphone-statistics-en.png`). Der folgende Befehl erzeugt die beiden gerahmten WebP-Größen in `public/assets/screens/en/`. Solange für eine Ansicht kein englisches Bildpaar vorliegt, verwendet die englische Seite die vorhandene deutsche Aufnahme.

```sh
python3 scripts/prepare_screens.py --english "../Resources/EN Screenshots"
python3 scripts/build.py
```
