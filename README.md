# Movie Manager Website

Die fertige Website liegt in `public/`. Öffne `public/index.html` per Doppelklick im Browser. Alle Bilder, Icons, Styles und Interaktionen werden lokal geladen. Für die Vorschau und das Hosting brauchst du weder ein Konto noch einen API-Schlüssel für Filmdaten.

## Änderungen vornehmen

| Was möchtest du ändern? | Datei oder Ordner |
| --- | --- |
| Überschriften, Beschreibungen, Navigation, Bildbeschreibungen und Presse | `src/locales/de.json` |
| App Store, Datenschutz, Support, Kontakt und endgültige Webadresse | `src/links.json` |
| Grundfarben, Abstände, Schrift, Gerätegrößen und Breakpoints | `public/styles.css` |
| Screenshotwechsel, mobiles Menü und Bewegung beim Scrollen | `public/app.js` |
| Reihenfolge und Aufbau der Abschnitte | `src/templates/index.html` |
| Geräte, Icons und wiederverwendbare HTML-Elemente | `scripts/build.py` |
| Veröffentlichte Kontaktdaten und Rechtstexte | `public/impressum.html`, `public/datenschutz.html` |
| Screenshots, App-Icon, Store-Badge und Vorschaubild | `public/assets/` |

**Texte bearbeiten.** Ändere beispielsweise `discover.body` in `de.json`, speichere die Datei und führe im Projektordner den folgenden Befehl aus. Er erzeugt die fertige Startseite mit Python 3. Zusätzliche Pakete werden dafür nicht benötigt.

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

Die fertigen Gerätebilder liegen in `public/assets/screens/`. Die Einträge unter `choices` und `alt` in der Sprachdatei steuern Bildauswahl und Bildbeschreibungen. Unter `library.ipad` und `library.iphone` legst du die beiden festen Mediathek-Ansichten fest.

**Presse aktivieren.** Unter `press` sind Einträge für ifun und appgefahren vorbereitet. Trage pro Artikel die tatsächliche Überschrift unter `headline` und die Adresse unter `url` ein. Optional kannst du unter `logo` den relativen Pfad zu einem freigegebenen Logo ergänzen. Nach dem Erzeugen der Seite erscheinen vollständige Einträge oberhalb des Downloadbereichs.

**Weitere Sprachen vorbereiten.** Kopiere `src/locales/de.json` beispielsweise nach `en-GB.json`, `fr.json`, `it.json`, `es.json`, `pt-PT.json` oder `uk.json`. Übersetze die Texte und Bildbeschreibungen, behalte Schlüssel und Bildnamen bei und ändere das Feld `lang`. Mit `python3 scripts/build.py --locale en-GB` erzeugst du die englische Variante als `public/index.html`. Der Build erzeugt jeweils eine Sprachversion. Für parallele Sprachverzeichnisse kannst du die Ausgaben getrennt veröffentlichen. Für fremdsprachige Veröffentlichungen auch das deutsche Store-Badge und das Social-Media-Bild in der jeweiligen Ausgabe lokalisieren. Mit dem Standardbefehl erzeugst du wieder die deutsche Seite.
