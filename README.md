# Spam-Catcher-Telefon

**Ein Telefon, das Werbeanrufer beschäftigt, damit du es nicht musst** · Version 0.1.0

**⬇️ [Paket 0.1.0 direkt herunterladen](https://raw.githubusercontent.com/WolfHenk/Spam-Catcher-Telefon/v0.1.0/releases/spam-catcher-telefon_0.1.0_all.deb)** · [Prüfsumme](https://raw.githubusercontent.com/WolfHenk/Spam-Catcher-Telefon/v0.1.0/releases/spam-catcher-telefon_0.1.0_all.deb.sha256)

Zum fünften Mal hat heute dein Telefon geklingelt, und wieder war es nur irgendjemand, der dir irgendwelchen Scheiß
verkaufen wollte. Ist dir das auch schon passiert? Genau dafür haben wir das Spam-Catcher-Telefon entwickelt.

Der Spammer ruft an und kommt erst einmal in ein Menü. Da darf er auswählen, mit wem er sprechen will. Und dann wird es
immer komplizierter. Er taucht immer tiefer ein in die Menüwelt einer KI-generierten Telefoniesoftware, aus der er
gesunden Geistes nie mehr herauskommt.

Das Spam-Catcher-Telefon meldet sich wie ein ganz normales IP-Telefon an der FRITZ!Box an. Es läuft auf einem Raspberry Pi
oder einem anderen Rechner mit Debian oder Ubuntu und braucht weder Internetdienst noch Cloud.

| | |
|---|---|
| Version | 0.1.0, erste Veröffentlichung |
| Läuft auf | Debian ab 12, Ubuntu ab 24.04, Raspberry Pi OS ab 12 |
| Geprüft mit | Debian 13 und 12 auf einem ARM-Rechner (64 Bit), Ubuntu 24.04 auf einem PC, jeweils mit nachgebauter FRITZ!Box. 32-Bit-Raspberry noch ungeprüft |
| Braucht | FRITZ!Box mit IP-Telefon-Funktion, etwa 40 MB Platz |
| Lizenz | [Spam-Catcher-Telefon-Lizenz 1.1](LICENSE), kostenlos, auch gewerblich |

## Bitte zuerst lesen: Die Nummer gehört danach den Spammern

Unter der Rufnummer, die du dem Spam-Catcher-Telefon gibst, erreicht dich **kein normaler Mensch mehr**. Jeder, der dort
anruft, landet im Labyrinth. Nimm also eine Nummer, die nur noch Werbeanrufer benutzen, und sag allen anderen rechtzeitig
deine neue Nummer.

- **Niemals** eine Nummer nehmen, unter der dich Ärzte, Pflegedienst, Schule oder ein Hausnotruf erreichen müssen.
- Für Verwandte mit einer uralten Nummer gibt es im Hauptmenü die Taste 4. Sie werden nicht gequält, sondern gebeten, eine
  E-Mail zu schreiben.

## Installieren

1. In der FRITZ!Box unter „Telefonie“, „Telefoniegeräte“ ein neues Gerät einrichten: „Telefon“, dann „LAN/WLAN (IP-Telefon)“.
   Benutzername und Kennwort vergeben und merken. Als Rufnummer für ankommende Anrufe **nur** die Spam-Nummer auswählen.
2. Alle anderen Telefone und den Anrufbeantworter von dieser Rufnummer abmelden, sonst klingelt es dort mit.
3. Das Paket herunterladen (Link oben) und im selben Ordner installieren:

   ```
   sudo apt install ./spam-catcher-telefon_0.1.0_all.deb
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

Empfehlung: In der FRITZ!Box für dieses Telefon alle abgehenden Gespräche sperren. Es braucht keine.

## Was den Anrufer erwartet

- Ein Hauptmenü mit Hausherr, Hausherrin, sonstigen Anliegen, Verwandten und Meinungsumfragen, dahinter rund 80 weitere Stationen
- Eine Spracherkennung, die immer das Gegenteil versteht
- Eigene Abteilungen für Masseure, besondere Dienstleistungen und Lehrkräfte
- Eine Technikabteilung mit eigener Telegrafie-Station: 50 Buchstaben pro Minute, Bleistift bereithalten
- Ein Modem, das sehr überzeugend klingt, wenn man noch nie eins gehört hat
- Wer ungeduldig auf die Tasten hämmert, wird umsorgt: Blutdruck, ein Glas Wasser, ein Spaziergang, ein Wiegenlied
- Ab der vierten Minute kann die Leitung gestört sein: Amtliche Signal-Rauschabstands-Kontrollmessungen dulden keinen Aufschub

Nach einer Stunde verabschiedet sich das Telefon freundlich. Alle Ansagen stehen in [BAUM.md](src/BAUM.md), Vorsicht, das
verrät die Pointen.

## Einstellungen

Alles steht in `/etc/spam-catcher-telefon/spam-catcher.conf`. Nach jeder Änderung den Dienst neu starten.

| Einstellung | Bedeutung | Vorgabe |
|---|---|---|
| `FRITZBOX` | Name oder Adresse der FRITZ!Box | `fritz.box` |
| `BENUTZERNAME`, `KENNWORT` | Zugangsdaten des IP-Telefons | leer |
| `MAX_MINUTEN` | Längste Gesprächsdauer | 60 |
| `STOERUNGEN_PROZENT` | In so viel Prozent der Gespräche kommt jede Störung vor, höchstens einmal je Gespräch | 50 |
| `MITSCHNITT` | Gespräche als MP3 speichern | nein |
| `MITSCHNITT_HINWEIS` | Der Anrufer hört am Anfang, dass aufgezeichnet wird | ja |
| `MITSCHNITT_ORDNER` | Wohin, auch ein eingebundenes NAS | `/var/lib/spam-catcher-telefon/mitschnitte` |

Die Einstelldatei enthält das Kennwort und ist deshalb nur für root und den Dienst lesbar.

## Mitschneiden

Technisch ist das Mitschneiden möglich, **erlaubt ist es ohne Zustimmung des Anrufers nicht.** In Deutschland ist die
heimliche Aufnahme eines nichtöffentlich gesprochenen Wortes strafbar (§ 201 StGB), und auch das Weitergeben oder
Veröffentlichen solcher Mitschnitte kann eine Straftat sein. Andere Länder haben eigene Regeln.

Deshalb ist der Mitschnitt ab Werk aus. Wer ihn einschaltet, bekommt eine Ansage dazu: „Dieses Gespräch wird aufgezeichnet.
Wenn Sie damit nicht einverstanden sind, legen Sie bitte jetzt auf.“ Diese Ansage lässt sich abschalten, die Verantwortung
dafür trägt allein, wer das tut.

Der Autor geht davon aus, dass ein überführter Spammer kaum Anzeige erstatten wird. Erlaubt wird die heimliche Aufnahme
dadurch nicht, und eine Rechtsberatung ist dieser Text auch nicht.

Ein Mitschnitt braucht etwa 15 MB je Stunde. Zum Anhören ohne `sudo` den eigenen Benutzer in die Gruppe aufnehmen und neu
anmelden: `sudo adduser $USER spam-catcher`. Für ein NAS den Ordner auf dem Rechner einbinden und dem Benutzer
`spam-catcher` Schreibrechte geben. Ist das Ziel nicht erreichbar, wartet die Datei auf dem Rechner und wird nach dem
nächsten Gespräch noch einmal abgelegt.

## Wenn es nicht klappt

| Meldung im Protokoll | Was tun |
|---|---|
| `NICHT GESTARTET: …` | In der Einstelldatei stimmt etwas nicht, die Meldung nennt die Stelle |
| `ANMELDUNG FEHLGESCHLAGEN` | Adresse, Benutzername und Kennwort mit der FRITZ!Box vergleichen |
| `baresip oder Steuerung unerwartet beendet`, alle paar Sekunden | Ist IPv6 auf dem Rechner ganz abgeschaltet? Die ältere baresip-Fassung in Debian 12 und Ubuntu 24.04 startet dann nicht |
| Angemeldet, aber es klingelt woanders | Die Rufnummer ist noch einem anderen Telefon zugeordnet |

## Entfernen

`sudo apt remove spam-catcher-telefon` entfernt das Programm, `sudo apt purge spam-catcher-telefon` auch Einstellungen
**und Mitschnitte unter `/var/lib/spam-catcher-telefon`**.

## Selbst weiterbauen

Das Menü steht vollständig in `src/menue.py`. Nach Änderungen mit `python3 ansagen.py STIMME.onnx ansagen` neu sprechen
lassen (braucht `piper-tts` und eine Stimme mit 16 kHz), mit `python3 test_ablauf.py` prüfen und mit `./paket.sh` verpacken.

## Wer da spricht

- Menüansagen: künstliche Stimme „Kerstin“ von [Piper](https://github.com/rhasspy/piper)
- Fehlverbindung: künstliche Stimme „Thorsten emotional“ von Piper
- Kontrollmessung und „Hallo?“: Wolfram Henkel, bei der Messung verstellt
- Musik: Brahms und Beethoven, von der Software selbst gespielt

FRITZ!Box ist eine Marke von FRITZ! (früher AVM). Dieses Projekt steht in keiner Verbindung zum Hersteller.
