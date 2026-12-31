# Spam-Catcher-Telefon

**Ein Telefon, das Werbeanrufer beschäftigt, damit du es nicht musst** · Version 0.5.0

**⬇️ [Paket 0.5.0 direkt herunterladen](https://raw.githubusercontent.com/WolfHenk/Spam-Catcher-Telefon/v0.5.0/releases/spam-catcher-telefon_0.5.0_all.deb)** · [Prüfsumme](https://raw.githubusercontent.com/WolfHenk/Spam-Catcher-Telefon/v0.5.0/releases/spam-catcher-telefon_0.5.0_all.deb.sha256)

Zum fünften Mal hat heute dein Telefon geklingelt, und wieder war es nur irgendjemand, der dir irgendwelchen Scheiß
verkaufen wollte. Ist dir das auch schon passiert? Genau dafür haben wir das Spam-Catcher-Telefon entwickelt.

Der Spammer ruft an und kommt erst einmal in ein Menü. Da darf er auswählen, mit wem er sprechen will. Und dann wird es
immer komplizierter. Er taucht immer tiefer ein in die Menüwelt einer KI-generierten Telefoniesoftware, aus der er
gesunden Geistes nie mehr herauskommt.

Das Spam-Catcher-Telefon meldet sich wie ein ganz normales IP-Telefon an der FRITZ!Box an. Es läuft auf einem Raspberry Pi
oder einem anderen Rechner mit Debian oder Ubuntu und braucht weder Internetdienst noch Cloud.

| | |
|---|---|
| Version | 0.5.0 |
| Läuft auf | Debian ab 12, Ubuntu ab 24.04, Raspberry Pi OS ab 12 |
| Geprüft mit | Debian 13 auf einem ARM-Rechner (32 Bit) mit nachgebauter FRITZ!Box, dazu echte Anrufe an einer FRITZ!Box 7590. Version 0.2.0 auch auf ARM mit 64 Bit, Version 0.1.0 auf Debian 12 und Ubuntu 24.04 (PC). Echter Raspberry noch ungeprüft |
| Braucht | FRITZ!Box mit IP-Telefon-Funktion, etwa 40 MB Platz |
| Lizenz | [Spam-Catcher-Telefon-Lizenz 1.1](LICENSE), kostenlos, auch gewerblich |

## Zwei Betriebsarten

Überleg dir zuerst, wer ins Labyrinth soll. Davon hängt ab, wie du die FRITZ!Box einstellst.

![Betriebsart 1: Jeder Anrufer der verseuchten Nummer landet im Labyrinth. Betriebsart 2: Nur wer im Spam-Telefonbuch steht, landet im Labyrinth, bei allen anderen klingelt dein Telefon](bilder/betriebsarten.svg)

### Betriebsart 1: Die spamverseuchte Nummer

Du hast eine Rufnummer, auf der fast nur noch Werbeanrufer anrufen. Die bekommt das Labyrinth ganz. Ab da gehört sie den
Spammern. Vielleicht kannst du sie nach zwei oder drei Jahren wieder normal benutzen, wenn sich herumgesprochen hat, dass dort
nur Unsinn zu hören ist. Versprechen können wir das nicht.

**WARNUNG: Jeder Anruf auf dieser Nummer läuft ins Leere.** Es klingelt nirgends, niemand geht ran, und ab Werk wird auch
niemand benachrichtigt. Egal, wer anruft: Er landet im Labyrinth. Nachrichten, Durchwahl und Webhook musst du selbst einschalten,
und auch dann erreicht dich darüber niemand zuverlässig.

- Sag allen, die dich wirklich erreichen sollen, vorher deine neue Nummer.
- **Niemals** eine Nummer nehmen, unter der dich Ärzte, Pflegedienst, Schule, Kindergarten oder ein Hausnotruf erreichen
  müssen. Es gibt zwar einen Menüpunkt für Lehrkräfte, aber auch der führt nur im Kreis.
- Für Verwandte mit einer uralten Nummer gibt es im Hauptmenü die Taste 4. Sie werden nicht gequält, sondern gebeten, sich auf
  einem anderen Weg zu melden. Auf Wunsch können sie auch eine [Nachricht hinterlassen](#nachricht-hinterlassen) oder sich mit
  einer [geheimen Durchwahl](#geheime-durchwahl) wirklich verbinden lassen.

### Betriebsart 2: Nur die Sperrliste

Die sanfte Art, zum Beispiel für die Oma, die ihre Nummer seit vierzig Jahren hat. Die Nummer bleibt, wie sie ist. Ins Labyrinth
kommt nur, wer im Telefonbuch mit den Sperrnummern steht. Bei allen anderen klingelt ganz normal das Telefon.

**Noch nicht erprobt:** Die einzelnen Schritte stehen so in den Anleitungen der FRITZ!Box, im Ganzen hat diese Betriebsart bei uns
noch niemand ausprobiert. Mach nach dem Einrichten unbedingt die beiden Probeanrufe unten. Ob es geklappt hat oder nicht,
schreib es bitte in ein [Issue](https://github.com/WolfHenk/Spam-Catcher-Telefon/issues), aber ohne deine Rufnummern.

- Ein neuer Werbeanrufer kommt beim ersten Mal noch durch. Danach trägst du ihn in die Liste ein.
- Wer seine Nummer unterdrückt oder ständig wechselt, wird nicht erkannt.
- Prüf die Liste gut: Arzt, Pflegedienst, Familie oder Hausnotruf dürfen **nie** hineingeraten.

Beides zugleich geht auch: eine verseuchte Nummer ganz und dazu die Sperrliste für alle anderen Nummern.

## Was du brauchst

Das Spam-Catcher-Telefon wird **nicht auf der FRITZ!Box installiert**, sondern auf einem eigenen kleinen Rechner, der
ständig läuft: auf einem Raspberry Pi, einem Tinker Board oder einem anderen Rechner mit Debian oder Ubuntu. Ein Raspberry Pi
ab Modell 3B genügt. Die FRITZ!Box sieht darin einfach ein weiteres Telefon.

Schließ den Rechner am besten mit einem **Netzwerkkabel** an und nicht über WLAN, sonst kann der Ton aussetzen.

## Installieren

1. In der FRITZ!Box unter „Telefonie“, „Telefoniegeräte“ ein neues Gerät einrichten: „Telefon“, dann „LAN/WLAN (IP-Telefon)“.
   Benutzername und Kennwort vergeben und merken. Als Rufnummer für ankommende Anrufe **nur** auswählen:
   - Betriebsart 1: die spamverseuchte Nummer
   - Betriebsart 2: eine freie Nummer, die du sonst nicht benutzt und niemandem gegeben hast. Sie ist nur der Eingang für die
     Umleitung. **Nicht** deine normale Nummer nehmen, sonst landen alle im Labyrinth

   ![Betriebsart 1: nur die verseuchte Nummer ankreuzen. Betriebsart 2: nur die freie Nummer ankreuzen](bilder/rufnummern.svg)

2. Alle anderen Telefone und den Anrufbeantworter von dieser Rufnummer abmelden, sonst klingelt es dort mit.
3. Das Paket herunterladen (Link oben) und im selben Ordner installieren:

   ```
   sudo apt install ./spam-catcher-telefon_0.5.0_all.deb
   ```
4. Benutzername und Kennwort in die Einstelldatei eintragen:

   ```
   sudo nano /etc/spam-catcher-telefon/spam-catcher.conf
   ```
5. Starten und nachsehen:

   ```
   sudo systemctl restart spam-catcher-telefon
   journalctl -u spam-catcher-telefon -n 20
   ```

   Steht dort „ANGEMELDET an der FRITZ!Box, das Telefon ist bereit“, ist es fertig. Nach einem Stromausfall startet alles
   von selbst wieder.

Empfehlung: In der FRITZ!Box für dieses Telefon alle abgehenden Gespräche sperren. Es braucht keine, solange du weder die echte
Zeitansage noch die geheime Durchwahl benutzt (siehe unten). Die Durchwahl ist nur mit erlaubten abgehenden Gesprächen erprobt.

## Betriebsart 2 einrichten: Gesperrte Nummern ins Labyrinth schicken

Viele haben in der FRITZ!Box schon ein Telefonbuch mit Sperrnummern. Diese Anrufer müssen nicht abgewiesen werden. Sie können
**alle** im Labyrinth landen, egal, welche deiner Rufnummern sie wählen:

1. **Sperre aufheben:** Unter „Telefonie“, „Rufbehandlung“, „Rufsperren“ die Sperre für dieses Telefonbuch löschen. Sonst
   kann es sein, dass die FRITZ!Box den Anruf abweist, statt ihn umzuleiten. Das Telefonbuch selbst bleibt erhalten.
2. **Umleitung anlegen:** Unter „Telefonie“, „Rufbehandlung“, „Rufumleitung“ auf „Neue Rufumleitung“ gehen und einstellen:
   - „Anrufe von“: „Gesamtes Telefonbuch“, darunter dein Telefonbuch mit den Sperrnummern und „an alle Rufnummern“
   - „an Telefon“: das Spam-Catcher-Telefon, hier heißt es „Labyrinth“
   - Art der Umleitung: sofort
3. **Ausprobieren, beide Richtungen:**
   - Deine Handynummer in das Sperr-Telefonbuch eintragen und deine normale Nummer anrufen. Das Labyrinth muss sich melden, und
     dein Telefon darf nicht klingeln.
   - Die Handynummer **wieder herausnehmen** und noch einmal anrufen. Jetzt muss ganz normal dein Telefon klingeln.

![Neue Rufumleitung in der FRITZ!Box: Anrufe von allen Nummern der Sperrliste gehen an das Telefon Labyrinth](bilder/rufumleitung.png)

Gut zu wissen:

- Nimm als Ziel das **Telefon** und nicht die Rufnummer. So bleibt der Anruf im Haus, kostet nichts und belegt keine zweite Leitung.
- Leite das ganze Telefonbuch um und nicht jede Nummer einzeln. Die FRITZ!Box erlaubt zusammen höchstens 32 Umleitungen und Sperren.
- Taucht deine Sperrliste in der Auswahl nicht auf, leg ein eigenes Telefonbuch an, zum Beispiel „Spam“, und übernimm die Nummern dorthin.
- Das Labyrinth nimmt immer nur einen Anrufer gleichzeitig an. Der nächste hört besetzt.

## Was den Anrufer erwartet

- Ein Hauptmenü mit Hausherr, Hausherrin, sonstigen Anliegen, Verwandten und Meinungsumfragen, dahinter rund 80 weitere Stationen
- Eine Spracherkennung, die immer das Gegenteil versteht
- Eigene Abteilungen für Masseure, besondere Dienstleistungen und Lehrkräfte
- Eine Technikabteilung mit eigener Telegrafie-Station: 50 Buchstaben pro Minute, Bleistift bereithalten
- Ein Modem, das sehr überzeugend klingt, wenn man noch nie eins gehört hat
- Wer ungeduldig auf die Tasten hämmert, wird umsorgt: Blutdruck, ein Glas Wasser, ein Spaziergang durch die Natur, ein Wiegenlied
- Ab der vierten Minute kann die Leitung gestört sein: Amtliche Signal-Rauschabstands-Kontrollmessungen dulden keinen
  Aufschub, und der Fernmeldestörungsdienst Alsfeld misst auch gern einmal nach

Nach einer Stunde verabschiedet sich das Telefon freundlich. Alle Ansagen stehen in [BAUM.md](src/BAUM.md), Vorsicht, das
verrät die Pointen.

## Einstellungen

Alles steht in `/etc/spam-catcher-telefon/spam-catcher.conf`. Nach jeder Änderung den Dienst neu starten.

| Einstellung | Bedeutung | Vorgabe |
|---|---|---|
| `FRITZBOX` | Name oder Adresse der FRITZ!Box | `fritz.box` |
| `BENUTZERNAME`, `KENNWORT` | Zugangsdaten des IP-Telefons | leer |
| `MAX_MINUTEN` | Längste Gesprächsdauer | 60 |
| `STOERUNGEN_PROZENT` | In so viel Prozent der Gespräche kommt jede Störung vor, höchstens einmal je Gespräch. Zwischen zwei Störungen liegen mindestens fünf Minuten | 50 |
| `ZEITANSAGE_MUSEUM` | Echte Zeitansage aus dem Museum, siehe unten | nein |
| `TELEFON_FLATRATE` | Bestätigung, dass eine Flatrate ins Festnetz besteht | nein |
| `MITSCHNITT` | Gespräche als MP3 speichern | nein |
| `MITSCHNITT_HINWEIS` | Der Anrufer hört am Anfang, dass aufgezeichnet wird | ja |
| `MITSCHNITT_ORDNER` | Wohin, auch ein eingebundenes NAS | `/var/lib/spam-catcher-telefon/mitschnitte` |
| `MESSPROTOKOLL` | Zu jedem Gespräch eine CSV-Datei mit Stationen, Tasten und Zeiten, ohne Ton | nein |
| `MESSPROTOKOLL_ORDNER` | Wohin, auch ein eingebundenes NAS | `/var/lib/spam-catcher-telefon/messprotokolle` |
| `NACHRICHTEN` | Anrufer können eine echte Nachricht aufsprechen, siehe unten | nein |
| `NACHRICHTEN_ORDNER` | Wohin, auch ein eingebundenes NAS | `/var/lib/spam-catcher-telefon/nachrichten` |
| `DURCHWAHL` | Verwandte können sich mit einem echten Telefon verbinden lassen, siehe unten | nein |
| `DURCHWAHL_CODE` | Geheimzahl dafür, die richtige Antwort auf die Familienfrage, 6 bis 12 Ziffern | `123458` |
| `DURCHWAHL_ZIEL` | Internes Telefon an der FRITZ!Box, das dann klingelt | `**610` |
| `WEBHOOK_BEGINN`, `WEBHOOK_ENDE` | Adressen, die bei Gesprächsbeginn und -ende aufgerufen werden, siehe unten | leer |

Die Einstelldatei enthält das Kennwort und ist deshalb nur für root und den Dienst lesbar.

## Eigene Ansagen

Jede Ansage lässt sich austauschen, zum Beispiel damit im Hauptmenü dein Name vorkommt. Leg dazu eine WAV-Datei (8000 Hz, mono,
16 Bit) in den Ordner `/etc/spam-catcher-telefon/ansagen` und starte den Dienst neu. Sie muss heißen wie die Station in
[BAUM.md](src/BAUM.md), das Hauptmenü also `haupt.wav`. Den Ordner legst du selbst an. Ein Update lässt ihn in Ruhe, und wenn du
eine Datei wieder löschst, kommt die mitgelieferte Ansage zurück.

So wird aus einer beliebigen Aufnahme eine passende Datei: `sox aufnahme.wav -r 8000 -c 1 -b 16 haupt.wav`

## Echte Zeitansage aus dem Museum

Wer beim Wiegenlied ungeduldig wird, bekommt die Uhrzeit angesagt. Ab Werk macht das die künstliche Stimme. Auf Wunsch kommt
die historische Zeitansage vom [Telefonmuseum Telekom-Historik e.V.](https://www.telekom-historik.de) in Bochum.

Zu hören ist dann ein Gerät des Museums: die Magnetton-Großanlage von Siemens & Halske aus dem Jahr 1958 mit drei
Endlos-Tonbändern. Die Stimme, die damals in ganz Deutschland die Uhrzeit ansagte, gehört Elvira Bader vom Funkamt Hamburg.

**Achtung, Kosten:** Dafür ruft dein Anschluss selbst eine Festnetznummer in Bochum an, 0234 33881838. Ohne Flatrate ins
Festnetz können Gebühren anfallen. Deshalb ist die Funktion aus und startet nur, wenn beide Zeilen auf `ja` stehen:

```
ZEITANSAGE_MUSEUM=ja
TELEFON_FLATRATE=ja
```

Mit der zweiten Zeile bestätigst du, dass du eine solche Flatrate hast und alle Gebühren selbst trägst. Abgehende Gespräche
müssen in der FRITZ!Box dann erlaubt sein. Ein Anruf in Bochum endet spätestens nach zehn Minuten. Kommt keine Verbindung
zustande oder fehlt das Kernelmodul `snd-aloop`, springt die eigene Stimme ein. Bitte geh sparsam damit um, dahinter steht
ein Verein und keine Telefongesellschaft.

## Geheime Durchwahl

Echte Verwandte können sich verbinden lassen. Nach Taste 4 und 1 fragt das Telefon, ob sie das möchten. Wer die Eins drückt, muss
eine Frage beantworten: Wann hat Uropa Ludwig zum ersten Mal Uroma Liesel seine Liebe gestanden? Stimmt das Datum, klingelt ein
echtes Telefon an deiner FRITZ!Box. Sonst heißt es „Falsch“. Nach drei falschen Antworten
legt das Telefon auf, oder es bietet mit `NACHRICHTEN=ja` eine Nachricht an.

```
DURCHWAHL=ja
DURCHWAHL_CODE=TTMMJJ
DURCHWAHL_ZIEL=**610
```

Das Datum legst du fest und erzählst es der Familie. Die mitgelieferte Zahl 123458 ist nur ein Beispiel, bitte
ändern. Das Ziel ist die interne Nummer des Telefons, sie steht in der FRITZ!Box unter „Telefonie“, „Telefoniegeräte“.
Nummern nach draußen sind nicht erlaubt, damit niemand auf deine Kosten telefoniert. Für eine
andere Frage legst du eine [eigene Ansage](#eigene-ansagen) `ludwig.wav` an, die Antwort darf 6 bis 12 Ziffern haben.

Die FRITZ!Box übernimmt das Gespräch sofort, das Spam-Catcher-Telefon ist dann wieder frei. Nimmt niemand ab, kann es deshalb nicht
mehr eingreifen. Nur wenn die FRITZ!Box die Weitergabe ablehnt, sagt es, dass niemand erreichbar ist, und bietet mit `NACHRICHTEN=ja`
eine Nachricht an. Erprobt an einer FRITZ!Box 7590 mit einem Anruf vom Handy. Die eingetippten Ziffern erscheinen weder im Protokoll noch in der CSV-Datei; in einem `MITSCHNITT` des ganzen Gesprächs sind die Tastentöne aber zu hören.

## Nachricht hinterlassen

Mit `NACHRICHTEN=ja` wird an zwei Stellen wirklich aufgenommen:

- **Verwandte** (Taste 4) hören nach der ernst gemeinten Ansage, dass sie jetzt eine Nachricht hinterlassen können.
- **Alle anderen** bekommen das Angebot, nachdem ihr Modem versagt hat. Hier wird erst die Tonbandkassette gewechselt, und bei
  einem Durchgang bleibt es auch nicht.

Aufgenommen wird nur nach der Ansage und dem Signalton, höchstens drei Minuten, bis zur Raute, zum Auflegen oder zu zehn Sekunden
Stille. Jede Nachricht wird eine MP3-Datei mit Datum, Uhrzeit und Rufnummer im Namen, am Ende steht `_Verwandte` oder `_Nachricht`.
Das sind personenbezogene Daten: anhören, erledigen, löschen, nicht herumreichen. Braucht Debian 13 oder Raspberry Pi OS 13.

## Webhook: etwas schalten, solange jemand dran ist

Leuchtet es rot, steckt gerade einer im Labyrinth: Das Spam-Catcher-Telefon kann bei Gesprächsbeginn und Gesprächsende je eine
Webadresse aufrufen. Damit lässt sich alles schalten, was auf einen einfachen Aufruf (GET) hört, etwa eine Funksteckdose.

Shelly der ersten Generation:

```
WEBHOOK_BEGINN=http://192.0.2.10/relay/0?turn=on&timer=3900
WEBHOOK_ENDE=http://192.0.2.10/relay/0?turn=off
```

Homematic, hier wird in der CCU eine Systemvariable vom Typ Logikwert gesetzt, den Rest erledigt ein CCU-Programm:

```
WEBHOOK_BEGINN=http://ccu:8181/x.exe?r=dom.GetObject("Spamfaenger_aktiv").State(true)
WEBHOOK_ENDE=http://ccu:8181/x.exe?r=dom.GetObject("Spamfaenger_aktiv").State(false)
```

Der Anrufer merkt davon nichts, auch wenn das Gerät nicht antwortet. Ein misslungener Aufruf wird bis zu fünfmal wiederholt. Beim
Starten und Beenden des Dienstes wird vorsichtshalber `WEBHOOK_ENDE` aufgerufen. Fällt der Rechner mitten im Gespräch aus, kann er
nicht mehr ausschalten, gib dem Gerät deshalb eine eigene Abschaltzeit von gut einer Stunde. Die CCU muss Aufrufe von diesem
Rechner ohne Anmeldung erlauben.

## Mitschneiden

Technisch ist das Mitschneiden möglich, **erlaubt ist es ohne Zustimmung des Anrufers nicht.** In Deutschland ist die
heimliche Aufnahme eines nichtöffentlich gesprochenen Wortes strafbar (§ 201 StGB), und auch das Weitergeben oder
Veröffentlichen solcher Mitschnitte kann eine Straftat sein. Andere Länder haben eigene Regeln.

Deshalb ist der Mitschnitt ab Werk aus. Die Ansage für den Anrufer ist eine eigene Einstellung, `MITSCHNITT_HINWEIS`: „Dieses
Gespräch wird aufgezeichnet. Wenn Sie damit nicht einverstanden sind, legen Sie bitte jetzt auf.“ Sie steht ab Werk auf `ja`
und lässt sich abschalten. Die Verantwortung dafür trägt allein, wer das tut.

Der Autor geht davon aus, dass ein überführter Spammer kaum Anzeige erstatten wird. Erlaubt wird die heimliche Aufnahme
dadurch nicht, und eine Rechtsberatung ist dieser Text auch nicht.

Kleine Schwäche: Mit jedem Tastendruck rutscht die Stimme des Anrufers im Mitschnitt rund eine Viertelsekunde nach hinten. Wer
viel hämmert, antwortet dort also scheinbar mit Verspätung.

Ein Mitschnitt braucht etwa 15 MB je Stunde. Zum Anhören ohne `sudo` den eigenen Benutzer in die Gruppe aufnehmen und neu
anmelden: `sudo adduser $USER spam-catcher`. Für ein NAS den Ordner auf dem Rechner einbinden und dem Benutzer
`spam-catcher` Schreibrechte geben. Ist das Ziel nicht erreichbar, wartet die Datei auf dem Rechner und wird nach dem
nächsten Gespräch noch einmal abgelegt.

## Messprotokoll

Wer nur wissen will, wie lange ein Anrufer durchhält und wo er aufgibt, braucht keine Aufnahme. Mit `MESSPROTOKOLL=ja` entsteht zu
jedem Gespräch eine CSV-Datei: jede Station und jede Taste mit der Sekunde, ganz ohne Ton und deshalb auch ohne Ansage am
Anfang. Im Dateinamen stehen Datum, Uhrzeit und Rufnummer. Das sind personenbezogene Daten, also bitte nicht herumreichen.

## Wenn es nicht klappt

| Meldung im Protokoll | Was tun |
|---|---|
| `NICHT GESTARTET: …` | In der Einstelldatei stimmt etwas nicht, die Meldung nennt die Stelle |
| `ANMELDUNG FEHLGESCHLAGEN` | Adresse, Benutzername und Kennwort mit der FRITZ!Box vergleichen |
| `baresip oder Steuerung unerwartet beendet`, alle paar Sekunden | Ist IPv6 auf dem Rechner ganz abgeschaltet? Die ältere baresip-Fassung in Debian 12 und Ubuntu 24.04 startet dann nicht |
| `Tasten werden nur als Meldung der FRITZ!Box erkannt` | Siehe unten, „Tasten kommen nicht an“ |
| Angemeldet, aber es klingelt woanders | Die Rufnummer ist noch einem anderen Telefon zugeordnet |

### Tasten kommen nicht an

Bei manchen Anrufern meldet die FRITZ!Box nur die erste Taste, alle weiteren kommen bloß als Ton. Der Anrufer steckt dann
fest. Seit Version 0.3.0 hört das Spam-Catcher-Telefon deshalb zusätzlich auf die Tastentöne. Der Ton wird dabei nur im
Arbeitsspeicher auf Tasten untersucht und sofort verworfen. Nur eine hinterlassene Nachricht wird gespeichert.

Das geht mit Debian 13 und Raspberry Pi OS 13. In Debian 12 und Ubuntu 24.04 ist baresip zu alt dafür, dort zählen weiterhin nur
die Meldungen der FRITZ!Box.

## Entfernen

`sudo apt remove spam-catcher-telefon` entfernt das Programm, `sudo apt purge spam-catcher-telefon` auch Einstellungen
**und Mitschnitte, Nachrichten und Messprotokolle unter `/var/lib/spam-catcher-telefon`**.

## Selbst weiterbauen

Das Menü steht vollständig in `src/menue.py`. Nach Änderungen mit `python3 ansagen.py STIMME.onnx ansagen` neu sprechen
lassen (braucht `piper-tts` und eine Stimme mit 16 kHz), mit `python3 test_ablauf.py` prüfen und mit `./paket.sh` verpacken.

Programmieren muss man dafür nicht können. Das Ganze ist im Gespräch mit einer KI entstanden und lässt sich genauso erweitern:
Gib Claude oder ChatGPT den Ordner `src` und beschreib, welche Abteilung deinem Labyrinth noch fehlt.

## Wer da spricht

- Menüansagen: künstliche Stimme „Kerstin“ von [Piper](https://github.com/OHF-Voice/piper1-gpl), Stimme gemeinfrei (CC0)
- Fehlverbindung: künstliche Stimme „Thorsten emotional“ von [Thorsten Müller](https://github.com/thorstenMueller/Thorsten-Voice) für Piper, gemeinfrei (CC0)
- Kontrollmessung, Störungsdienst und „Hallo?“: Wolfram Henkel, bei der Messung verstellt
- Musik: Brahms und Beethoven, von der Software selbst gespielt
- Landpartie: echte Aufnahmen von [Freesound](https://freesound.org), frei nach CC0, Nummern 352870, 387426, 418102, 425241, 428146, 443322,
  466795, 506675, 529573, 721620, 734533, 810908, 842313 und 851186
- Kassettenwechsel und Bandsalat: ebenfalls Freesound, frei nach CC0, Nummern 98330, 275631, 524635, 622237, 626275, 635656 und 680834
- Der „Traktor“ in der Landpartie: [Tank Moving sfx](https://pixabay.com/de/sound-effects/film-spezialeffekte-tank-moving-sfx-319878/) von Kave_msri, bearbeitet, nach der
  [Pixabay-Inhaltslizenz](https://pixabay.com/en/service/license/). Sie erlaubt nicht, die Aufnahme einzeln weiterzugeben

FRITZ!Box ist eine Marke von FRITZ! (früher AVM). Dieses Projekt steht in keiner Verbindung zum Hersteller.

---

<sub>Kleingedrucktes: Ich wünsche mir, wohlgemerkt, ich wünsche es mir nur, dass mir Leute, die das Spam-Catcher-Telefon benutzen,
ihre Labyrinth-Nummer verraten. Dann kann ich auch einmal anrufen und meinen Spaß haben. Das geht über ein
[Issue](https://github.com/WolfHenk/Spam-Catcher-Telefon/issues), dort kann die Nummer allerdings jeder lesen. Natürlich kann der geneigte User seine Nummer auch auf meinem Telefonanschluss hinterlassen: +49 6643 8718</sub>

**Warnhinweis: Dieses System kann erhöhte Spuren von Sarkasmus und Ironie enthalten. Verwendung auf eigene Gefahr. Es wird nicht für die geistige Unversehrtheit unschuldiger Anrufer oder Callcenter-Mitarbeiter:innen gehaftet.**
