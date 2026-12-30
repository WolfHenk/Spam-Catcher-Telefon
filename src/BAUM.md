# Spam-Catcher-Telefon – welche Ansage wann kommt

Erzeugt von `baum.py` aus `menue.py`, nicht von Hand ändern.

Überall gilt: 0 = Hauptmenü, Stern = ein Schritt zurück, unbelegte Taste = `warte_taste`, 10 s Stille = `warte_still`. 4 Tasten in 2.5 s führen der Reihe nach zu `sorge_1`, `sorge_2`, `sorge_3`, `wiegenlied`. Rund 15% der Tasten landen stattdessen bei `zufall`. Nach 60 min kommt `ende_zeit`.

## haupt

> Guten Tag, Sie sind mit dem automatischen Sprachdienst verbunden. Möchten Sie den Hausherrn sprechen, drücken Sie die Eins. Möchten Sie die Hausherrin sprechen, drücken Sie die Zwei. Für sonstige Anliegen drücken Sie die Drei. Sind Sie ein Verwandter, der eine sehr alte Rufnummer verwendet, drücken Sie die Vier. Führen Sie eine Meinungsumfrage durch, drücken Sie die Fünf. Mit der Null gelangen Sie jederzeit hierher zurück. Mit der Stern-Taste gelangen Sie einen Schritt zurück.

- Taste 1 → `herr`
- Taste 2 → `frau`
- Taste 3 → `sonstige`
- Taste 4 → `verwandt`
- Taste 5 → `sprache`

## verwandt

> Sind Sie wirklich mit uns verwandt und benutzen eine sehr alte Rufnummer von uns, drücken Sie die Eins. Wenn nicht, drücken Sie die Zwei.

- Taste 1 → `verwandt_ernst`
- Taste 2 → `sonstige`

## verwandt_ernst

> Schön, dass Sie anrufen. Diese Rufnummer verwenden wir nicht mehr. Bitte melden Sie sich auf einem anderen Weg bei uns, zum Beispiel per E-Mail oder mit einer Postkarte. Das ist ernst gemeint, wir freuen uns auf Ihre Nachricht, auf Wiederhören.

- danach: **auflegen**

## augenblick

> Einen Augenblick noch, bitte legen Sie nicht auf.

- danach: `nachricht_v`

## nachricht_v

> Sie können uns jetzt gleich eine Nachricht hinterlassen. Ihre Nachricht wird aufgezeichnet. Bitte sprechen Sie nach dem Ton, und drücken Sie zum Schluss die Raute. *[Musik/Ton: ton]*

- danach: `aufnahme_v`

## aufnahme_v

> (jetzt wird aufgenommen)

- danach: `nachricht_danke_v`
- Ende mit Raute, nach 10 s Stille oder 180 s; war nichts zu hören → `nachricht_leer_v`

## nachricht_danke_v

> Vielen Dank, Ihre Nachricht wurde gespeichert, auf Wiederhören.

- danach: **auflegen**

## verbinden_frage

> Einen Augenblick noch, bitte legen Sie nicht auf. Möchten Sie jetzt gleich persönlich mit uns verbunden werden, drücken Sie die Eins. Möchten Sie lieber eine Nachricht hinterlassen, drücken Sie die Zwei.

- Taste 1 → `ludwig`
- Taste 2 → `nachricht_v`
- 10 s Stille → `nachricht_v`

## verbinden_frage_nur

> Einen Augenblick noch, bitte legen Sie nicht auf. Möchten Sie jetzt gleich persönlich mit uns verbunden werden, drücken Sie die Eins. Möchten Sie das nicht, drücken Sie die Zwei.

- Taste 1 → `ludwig`
- Taste 2 → `wiederhoeren`
- 10 s Stille → `wiederhoeren`

## ludwig

> Dann geben Sie bitte jetzt ein, wann Uropa Ludwig zum ersten Mal Uroma Liesel seine Liebe gestanden hat. Bitte Tag, Monat und Jahr, jeweils mit zwei Ziffern.


## falsch

> Falsch, das war leider nicht die richtige Antwort.

- danach: `ludwig`

## falsch_ende

> Das war leider wieder falsch. In unserer Familie kennt dieses Datum eigentlich jeder.

- danach: **auflegen**

## wiederhoeren

> Vielen Dank für Ihren Anruf, auf Wiederhören.

- danach: **auflegen**

## durchstellen

> Vielen Dank, einen Augenblick bitte, Sie werden jetzt wirklich verbunden.

- danach: `durchstellen_fehler`

## durchstellen_fehler

> Leider ist gerade niemand erreichbar. Bitte versuchen Sie es später noch einmal.

- danach: **auflegen**

## nachricht_leer_v

> Wir haben leider nichts gehört. Bitte melden Sie sich auf einem anderen Weg bei uns, auf Wiederhören.

- danach: **auflegen**

## herr

> Sie möchten den Hausherrn sprechen. Ist Ihr Anliegen privat, drücken Sie die Eins. Ist Ihr Anliegen technisch, drücken Sie die Zwei. Möchten Sie lieber eine schriftliche Nachricht hinterlassen, drücken Sie die Drei. Gehören Sie zum Lehrkörper der zu unterrichtenden minderjährigen Person, die in diesem Hause wohnt, drücken Sie die Vier.

- Taste 1 → `sprache`
- Taste 2 → `technik`
- Taste 3 → `modem`
- Taste 4 → `schule`

## schule

> Schulische Angelegenheiten. Möchten Sie sich über die zu unterrichtende Person beschweren, drücken Sie die Eins. Möchten Sie etwas Erfreuliches mitteilen, drücken Sie die Zwei.

- Taste 1 → `schule_beschwerde`
- Taste 2 → `schule_lob`

## schule_beschwerde

> Der Hausherr geht davon aus, dass eine Lehrkraft, die sich beschweren muss, ihren Beruf verfehlt hat, weil sie sich beschweren muss. Stimmen Sie dem zu, drücken Sie die Eins. Möchten Sie sich auch darüber beschweren, drücken Sie die Zwei.

- Taste 1 → `schule_einsicht`
- Taste 2 → `schule_note`

## schule_einsicht

> Vielen Dank für Ihre Einsicht, sie wird im Zeugnis lobend erwähnt.

- danach: `schule_note`

## schule_note

> Zur weiteren Bearbeitung benötigen wir Ihre Selbsteinschätzung. Bitte geben Sie sich über die Tastatur eine Schulnote von Eins bis Sechs.

- Taste 1 → `schule_zeugnis`
- Taste 2 → `schule_zeugnis`
- Taste 3 → `schule_zeugnis`
- Taste 4 → `schule_zeugnis`
- Taste 5 → `schule_zeugnis`
- Taste 6 → `schule_zeugnis`

## schule_zeugnis

> Vielen Dank, Ihre Note wurde um eine Stufe herabgesetzt, da Sie die Aufgabe nicht selbstständig gelöst haben. Bitte wiederholen Sie die Klasse.

- danach: `herr`

## schule_lob

> Das ist erfreulich. Bitte teilen Sie es der zu unterrichtenden Person selbst mit. Sie hört so etwas viel zu selten.

- danach: `herr`

## technik

> Bitte wählen Sie das Fachgebiet. Für Elektrotechnik drücken Sie die Eins. Für Informationstechnik die Zwei. Für Rundfunktechnik die Drei. Für Automatisierungstechnik die Vier. Für Telegrafie drücken Sie die Fünf.

- Taste 1 → `elektro`
- Taste 2 → `informatik`
- Taste 3 → `rundfunk`
- Taste 4 → `automation`
- Taste 5 → `morse`

## elektro

> Sie haben Elektrotechnik gewählt. Betrifft Ihr Anliegen Gleichstrom, drücken Sie die Eins. Betrifft es Wechselstrom, drücken Sie die Zwei.

- Taste 1 → `sprache`
- Taste 2 → `wechselstrom`

## wechselstrom

> Sie haben Wechselstrom gewählt. Für Einphasenwechselstrom drücken Sie die Eins. Für Dreiphasenwechselstrom drücken Sie die Drei. Die Zwei ist nicht belegt.

- Taste 1 → `sprache`
- Taste 3 → `sprache`

## informatik

> Informationstechnik. Betrifft Ihr Anliegen ein Gerät, das eingeschaltet ist, drücken Sie die Eins. Ist das Gerät ausgeschaltet, drücken Sie die Zwei. Rufen Sie wegen eines Problems an, das nicht Sie, sondern angeblich wir haben, drücken Sie die Drei.

- Taste 1 → `sprache`
- Taste 2 → `sprache`
- Taste 3 → `fernwartung`

## fernwartung

> Vielen Dank für Ihre Aufmerksamkeit. Betrifft das Problem einen Computer, den wir besitzen, drücken Sie die Eins. Betrifft es einen Computer, den wir nicht besitzen, drücken Sie die Zwei. Betrifft es Ihren eigenen Computer, drücken Sie die Drei.

- Taste 1 → `sprache`
- Taste 2 → `angebot`
- Taste 3 → `technik`

## rundfunk

> Sie haben Rundfunktechnik gewählt. Für den Empfang drücken Sie die Eins. Für das Senden drücken Sie die Zwei.

- Taste 1 → `wellen`
- Taste 2 → `wellen`

## wellen

> Bitte wählen Sie den Wellenbereich. Für Langwelle drücken Sie die Eins. Für Mittelwelle drücken Sie die Zwei. Für Kurzwelle drücken Sie die Drei. Für eine Wellenlänge, die Ihnen persönlich angenehm ist, die Vier.

- Taste 1 → `sprache`
- Taste 2 → `sprache`
- Taste 3 → `sprache`
- Taste 4 → `sprache`

## automation

> Automatisierungstechnik. Möchten Sie mit einem Menschen über Automaten sprechen, drücken Sie die Eins. Möchten Sie mit einem Automaten über Menschen sprechen, drücken Sie die Zwei.

- Taste 1 → `sprache`
- Taste 2 → `sprache`

## morse

> Sie haben Telegrafie gewählt. Verstehen Sie Morsezeichen, drücken Sie die Eins. Verstehen Sie keine Morsezeichen, drücken Sie die Zwei.

- Taste 1 → `morse_ja`
- Taste 2 → `morse_nein`

## morse_ja

> Das ist sehr gut, bitte schreiben Sie jetzt mit. *[Musik/Ton: morse]*

- danach: `technik`

## morse_nein

> Eine fernmeldetechnische Verständigung auf diesem Wege ist somit nicht möglich.

- danach: `technik`

## frau

> Sie möchten die Hausherrin sprechen. Gehören Sie zu den Freunden oder Bekannten, drücken Sie die Eins. Rufen Sie für ein Kaufhaus oder einen Supermarkt an, drücken Sie die Zwei. Für Masseure und Callboys die Drei. Für alle sonstigen Anrufer die Vier.

- Taste 1 → `freunde`
- Taste 2 → `kaufhaus`
- Taste 3 → `dienstleistung`
- Taste 4 → `frau_a`

## freunde

> Freunde und Bekannte. Kennen Sie die Hausherrin persönlich, drücken Sie die Eins. Kennt die Hausherrin Sie persönlich, drücken Sie die Zwei. Trifft beides zu, drücken Sie die Drei.

- Taste 1 → `frau_a`
- Taste 2 → `frau_a`
- Taste 3 → `frau_a`

## kaufhaus

> Kaufhäuser und Supermärkte. Betrifft Ihr Anruf eine Bestellung, drücken Sie die Eins. Betrifft er eine Bestellung, die noch nicht aufgegeben wurde, drücken Sie die Zwei.

- Taste 1 → `frau_a`
- Taste 2 → `frau_a`

## dienstleistung

> Hier ist die Abteilung für Masseure und Callboys. Bieten Sie medizinische Massagen an, drücken Sie die Eins. Bieten Sie besondere Dienstleistungen an, drücken Sie die Zwei.

- Taste 1 → `massage`
- Taste 2 → `besondere`

## massage

> Sie haben medizinische Massagen gewählt. Liegt Ihnen ein Rezept vor, drücken Sie die Eins. Liegt Ihnen kein Rezept vor, drücken Sie die Zwei.

- Taste 1 → `massage_kasse`
- Taste 2 → `massage_kasse`

## massage_kasse

> Rechnen Sie mit der gesetzlichen Krankenkasse ab, drücken Sie die Eins. Rechnen Sie mit einer privaten Krankenkasse ab, drücken Sie die Zwei. Sind Sie selbst verspannt, drücken Sie die Drei.

- Taste 1 → `frau_a`
- Taste 2 → `frau_a`
- Taste 3 → `sorge_1`

## besondere

> Sie haben besondere Dienstleistungen gewählt. Ihr Hausbesuch ist bereits bei uns vorgemerkt. Sind Sie bereits unterwegs, drücken Sie die Eins. Müssen Sie sich erst noch umziehen, drücken Sie die Zwei.

- Taste 1 → `besondere_art`
- Taste 2 → `besondere_art`

## besondere_art

> Bitte bringen Sie Ihre Arbeitskleidung mit. Für Leder drücken Sie die Eins. Für ausgefallenere Vorlieben drücken Sie die Zwei. Sind Sie in beiden Fachrichtungen ausgebildet, drücken Sie die Drei.

- Taste 1 → `besondere_leder`
- Taste 2 → `besondere_vorlieben`
- Taste 3 → `besondere_vorlieben`

## besondere_leder

> Sie haben sich für Leder entschieden. Für glattes Leder drücken Sie die Eins. Für Wildleder drücken Sie die Zwei. Bitte beachten Sie in beiden Fällen die Pflegehinweise.

- Taste 1 → `besondere_termin`
- Taste 2 → `besondere_termin`

## besondere_vorlieben

> Sie haben ausgefallenere Vorlieben gewählt. Bringen Sie Ihr eigenes Werkzeug mit, drücken Sie die Eins. Erwarten Sie, dass es gestellt wird, drücken Sie die Zwei.

- Taste 1 → `besondere_termin`
- Taste 2 → `besondere_termin`

## besondere_termin

> Vielen Dank, wir haben uns alle Einzelheiten notiert. Können Sie heute Abend, drücken Sie die Eins. Können Sie den ganzen Abend, drücken Sie die Zwei.

- Taste 1 → `verzogen`
- Taste 2 → `verzogen`

## frau_a

> Zur eindeutigen Zuordnung: Meinen Sie die Hausherrin dieses Hauses, drücken Sie die Eins. Meinen Sie die Hausherrin eines anderen Hauses, drücken Sie die Zwei.

- Taste 1 → `verzogen`
- Taste 2 → `frau`

## verzogen

> Die Hausherrin wohnt hier nicht mehr. Bitte erfragen Sie die Telefonnummer bei ihr persönlich und aktualisieren Sie Ihre Unterlagen. Sie werden nun mit dem Hauptmenü verbunden.

- danach: `haupt`

## sonstige

> Sonstige Anliegen. Möchten Sie etwas verkaufen, drücken Sie die Eins. Möchten Sie nichts verkaufen, aber ein Angebot unterbreiten, drücken Sie die Zwei. Trifft nichts davon zu, drücken Sie die Drei. Möchten Sie eine schriftliche Nachricht hinterlassen, drücken Sie die Vier.

- Taste 1 → `angebot`
- Taste 2 → `angebot`
- Taste 3 → `sprache`
- Taste 4 → `modem`

## modem

> Sie möchten eine schriftliche Nachricht hinterlassen. Das machen wir sehr gern, bitte schalten Sie jetzt Ihr Modem ein. Die Verbindung wird aufgebaut. *[Musik/Ton: modem]*

- danach: `modem_weg`

## modem_weg

> Wir bedauern sehr, dass Ihr Modem nicht geantwortet hat. Es muss jetzt mit der Sprache weitergehen.

- danach: `sprache`

## nachricht

> Dann zeichnen wir Ihre Nachricht jetzt auf. Warten Sie bitte ein paar Sekunden, ich muss noch die Tonbandkassette wechseln. *[Musik/Ton: kassette]*

- danach: `nachricht_jetzt`

## nachricht_jetzt

> So, das hätten wir. Bitte sprechen Sie jetzt, und drücken Sie zum Schluss die Raute. *[Musik/Ton: ton]*

- danach: `aufnahme_1`

## aufnahme_1

> (jetzt wird aufgenommen)

- danach: `bandsalat`
- Ende mit Raute, nach 10 s Stille oder 20 s; war nichts zu hören → `nachricht_leer`

## bandsalat

> (nur Geräusch) *[Musik/Ton: bandsalat]*

- danach: `bandstoerung`

## bandstoerung

> Halt, Moment bitte, wir haben eine technische Störung. Das Band hat sich leider im Gerät verheddert. Bitte sprechen Sie Ihre Nachricht erneut auf. *[Musik/Ton: ton]*

- danach: `aufnahme_2`

## aufnahme_2

> (jetzt wird aufgenommen)

- danach: `kontrolle`
- Ende mit Raute, nach 10 s Stille oder 180 s; war nichts zu hören → `nachricht_leer`

## kontrolle

> Vielen Dank, Ihre Nachricht wurde gespeichert. Zur Kontrolle spielen wir sie Ihnen noch einmal vor.

- danach: `wiedergabe`

## wiedergabe

> (die eigene Nachricht, leiernd)

- danach: `wiedererkannt`

## wiedererkannt

> Haben Sie sich wiedererkannt, drücken Sie die Eins. Klingen Sie sonst anders, drücken Sie die Zwei.

- Taste 1 → `sprache`
- Taste 2 → `stimmbruch`

## stimmbruch

> Das tut uns leid. Bitte lassen Sie Ihre Stimme gelegentlich von einem Fachbetrieb überprüfen. Es muss jetzt mit der Sprache weitergehen.

- danach: `sprache`

## nachricht_leer

> Wir haben leider nichts gehört. Vermutlich war die Kassette falsch herum eingelegt. Es muss jetzt mit der Sprache weitergehen.

- danach: `sprache`

## angebot

> Ihr Angebot ist uns wichtig. Ist es nur heute gültig, drücken Sie die Eins. War es bereits gestern nur heute gültig, drücken Sie die Zwei.

- Taste 1 → `sprache`
- Taste 2 → `sprache`

## sprache

> Damit wir Sie besser verstehen, nutzen wir eine moderne Spracherkennung. Möchten Sie fortfahren? Bitte sagen Sie nach dem Ton laut und deutlich Ja oder Nein. *[Musik/Ton: ton]*

- Taste 0 → `verstanden_ja`
- Taste 1 → `verstanden_nein`
- 5 s Stille → `sprache_taste`

## sprache_taste

> Vielen Dank für Ihre Antwort. Haben Sie Ja gesagt, dann drücken Sie bitte die Eins. Haben Sie Nein gesagt, dann drücken Sie bitte die Null.

- Taste 1 → `verstanden_nein`
- Taste 0 → `verstanden_ja`

## verstanden_nein

> Ich habe Nein verstanden, meinen Sie das wirklich so? Für Ja drücken Sie bitte die Eins. Für Nein drücken Sie bitte die Null.

- Taste 1 → `doppelt`
- Taste 0 → `verstanden_ja`

## verstanden_ja

> Ich habe Ja verstanden. Meinen Sie das wirklich so? Für Ja drücken Sie bitte die Eins. Für Nein drücken Sie bitte die Null.

- Taste 1 → `doppelt`
- Taste 0 → `verstanden_nein`

## doppelt

> Sie haben bestätigt, dass Sie das wirklich so meinen. Möchten Sie diese Bestätigung bestätigen, drücken Sie die Eins. Möchten Sie es lieber noch einmal laut sagen, drücken Sie die Null.

- Taste 1 → `angekuendigt`
- Taste 0 → `sprache`

## angekuendigt

> Vielen Dank für Ihre Antwort. Haben Sie diesen Anruf angekündigt, drücken Sie die Eins. Haben Sie ihn nicht angekündigt, drücken Sie die Zwei. Möchten Sie ihn hiermit ankündigen, drücken Sie die Drei.

- Taste 1 → `parkplatz`
- Taste 2 → `parkplatz`
- Taste 3 → `parkplatz`

## parkplatz

> Benötigen Sie für die Dauer des Gesprächs einen Parkplatz, drücken Sie die Eins. Benötigen Sie keinen Parkplatz, drücken Sie die Zwei. Stehen Sie bereits, drücken Sie die Drei.

- Taste 1 → `rufnummer`
- Taste 2 → `rufnummer`
- Taste 3 → `rufnummer`

## rufnummer

> Ihre Rufnummer wird geprüft. Ist Ihre Rufnummer unbekannt, drücken Sie die Eins. Ist Ihre Rufnummer nicht bekannt, drücken Sie die Zwei. Ist Ihnen der Unterschied nicht bekannt, drücken Sie die Drei.

- Taste 1 → `gewissen`
- Taste 2 → `gewissen`
- Taste 3 → `unterschied`

## unterschied

> Der Unterschied zwischen einer unbekannten und einer nicht bekannten Rufnummer ist uns ebenfalls nicht bekannt. Vielen Dank für Ihre Ehrlichkeit.

- danach: `gewissen`

## gewissen

> Bitte bestätigen Sie, dass Sie alle Angaben nach bestem Wissen und Gewissen gemacht haben. Für bestes Wissen drücken Sie die Eins. Für bestes Gewissen drücken Sie die Zwei. Beides gleichzeitig ist aus technischen Gründen nicht möglich.

- Taste 1 → `auswahl`
- Taste 2 → `auswahl`

## auswahl

> Ihre Auswahl liegt vor. Möchten Sie die Auswahl bestätigen, drücken Sie die Eins. Möchten Sie die Auswahl korrigieren, drücken Sie die Zwei. Möchten Sie die Auswahl überprüfen, drücken Sie die Drei.

- Taste 1 → `zufrieden`
- Taste 2 → `korrektur`
- Taste 3 → `pruefung`

## korrektur

> Zur Korrektur Ihrer Auswahl beginnen Sie bitte von vorn.

- danach: `haupt`

## pruefung

> Ihre Auswahl wurde überprüft. Es liegt eine Auswahl vor.

- danach: `auswahl`

## zufrieden

> Vielen Dank für Ihre Geduld. Bevor es weitergeht: Wie zufrieden waren Sie bisher mit unserem Sprachdienst? Für zufrieden drücken Sie die Eins. Für sehr zufrieden drücken Sie die Zwei. Weitere Antworten sind nicht vorgesehen.

- Taste 1 → `abschluss`
- Taste 2 → `abschluss`

## abschluss

> Vielen Dank für Ihre Bewertung. Ihre Angaben sind vollständig. Sie werden jetzt mit dem Hausherrn verbunden. *[Musik/Ton: freiton]*

- danach: `hallo`

## hallo

> [Aufnahme Hausherr: Hallo? Hallo, ich höre nichts. Hallo?]

- danach: `hallo_weg`

## hallo_weg

> Die Verbindung wurde leider getrennt. Da seit Ihrer ersten Angabe einige Zeit vergangen ist, müssen wir Ihre Angaben aus Gründen der Aktualität noch einmal aufnehmen.

- danach: `haupt`

## sorge_1

> Einen Moment bitte. Sie wirken ein wenig angespannt, und das ist nicht gut für die Gesundheit. Atmen Sie einmal ganz ruhig ein, und jetzt ganz langsam wieder aus. Sie sollten wirklich einmal nachsehen, ob Ihr Blutdruck noch in Ordnung ist. Möchten Sie die Telefonnummer des nächsten Arztes, drücken Sie die Eins. Möchten Sie zuerst über Ihren Blutdruck sprechen, drücken Sie die Zwei.

- Taste 1 → `arzt`
- Taste 2 → `blutdruck`

## arzt

> Das ist eine gute Entscheidung. Benötigen Sie einen Arzt in Ihrer Nähe, drücken Sie die Eins. Benötigen Sie einen Arzt in unserer Nähe, drücken Sie die Zwei. Bei ernsten Beschwerden legen Sie bitte auf und wählen Sie die Eins, Eins, Zwei.

- Taste 1 → `arzt_nah`
- Taste 2 → `arzt_nah`

## arzt_nah

> Die Telefonnummer des nächsten Arztes erhalten Sie in der Praxis des nächsten Arztes. Bitte fragen Sie dort freundlich nach. Wir bleiben so lange bei Ihnen.

- danach: `blutdruck`

## blutdruck

> Möchten Sie Ihren Blutdruck jetzt messen, drücken Sie die Eins. Möchten Sie ihn gemeinsam mit uns messen, drücken Sie die Zwei. Kennen Sie Ihren Blutdruck bereits, drücken Sie bitte den oberen Wert.

- Taste 1 → `messen`
- Taste 2 → `messen`
- Taste 3 → `messen`
- Taste 4 → `messen`
- Taste 5 → `messen`
- Taste 6 → `messen`
- Taste 7 → `messen`
- Taste 8 → `messen`
- Taste 9 → `messen`

## messen

> Das ist sehr gut, bitte setzen Sie sich bequem hin, und sprechen Sie während der Messung nicht. Die Messung beginnt jetzt. *[Musik/Ton: freude]*

- danach: `gemessen`

## gemessen

> Vielen Dank, leider konnten wir durch das Telefon keinen Wert ablesen. Fühlen Sie sich trotzdem besser, drücken Sie die Eins. Möchten Sie die Messung wiederholen, drücken Sie die Zwei.

- Taste 1 → `erholt`
- Taste 2 → `messen`

## erholt

> Das freut uns sehr, dann können wir jetzt ganz in Ruhe noch einmal von vorn beginnen.

- danach: `haupt`

## sorge_2

> Wir machen uns ein wenig Sorgen um Sie. Haben Sie heute schon genug getrunken? Wenn ja, drücken Sie die Eins. Wenn nein, holen Sie sich bitte ein Glas Wasser, wir warten gern, und drücken Sie dann die Zwei.

- Taste 1 → `spaziergang`
- Taste 2 → `spaziergang`

## spaziergang

> Das ist schön, denn auch ein kleiner Spaziergang kann Wunder wirken. Möchten Sie jetzt spazieren gehen, drücken Sie die Eins. Möchten Sie lieber sitzen bleiben und an einen Spaziergang denken, drücken Sie die Zwei.

- Taste 1 → `landpartie`
- Taste 2 → `wiegenlied`

## landpartie

> Dann gehen wir jetzt gemeinsam ein Stück spazieren. Atmen Sie tief durch, und genießen Sie die Ruhe. *[Musik/Ton: natur]*

- danach: `erfrischt`

## erfrischt

> So, jetzt fühlen Sie sich sicher besser. Dann können wir ja ganz in Ruhe noch einmal von vorn beginnen.

- danach: `haupt`

## sorge_3

> Ach, Sie Ärmster, Sie hatten sicher einen schweren Tag. Möchten Sie uns davon erzählen, drücken Sie die Eins, und sprechen Sie nach dem Ton. Möchten Sie lieber ein wenig zur Ruhe kommen, drücken Sie die Zwei.

- Taste 1 → `erzaehlen`
- Taste 2 → `wiegenlied`

## erzaehlen

> Wir hören Ihnen zu. *[Musik/Ton: ton]*

- Taste 1 → `erzaehlt`
- 20 s Stille → `erzaehlt`

## erzaehlt

> Das haben Sie sehr schön gesagt. Jetzt ruhen Sie sich erst einmal aus.

- danach: `wiegenlied`

## wiegenlied

> Lehnen Sie sich zurück, und schließen Sie die Augen. Wir spielen Ihnen eine kleine Melodie. *[Musik/Ton: wiegenlied]*

- jede Taste → `zeitfrage`
- 2 s Stille → `erholt`

## zeitfrage

> Oh, haben Sie etwa keine Zeit? *[Zeitansage]*

- jede Taste → `zeitansage`
- 20 s Stille → `zeit_gut`

## zeitansage

> (nur Zeitansage) *[Zeitansage]*

- jede Taste → `zeitansage`
- 20 s Stille → `zeit_gut`

## zeit_gut

> Sie wissen jetzt, wie viel Uhr es ist. Das ist gut. Wir leiten Sie jetzt zum Hauptmenü zurück.

- danach: `haupt`

## zufall

> Ich konnte Ihre Eingabe leider nicht verstehen. Wir leiten Sie jetzt zu einem zufälligen Gesprächspartner weiter. Bitte haben Sie einen Augenblick Geduld. *[Musik/Ton: freiton]*

- danach: `beschwerde`

## beschwerde

> Es tut uns sehr leid. Unser Beschwerdemanagement ist leider nicht am Platz.

- danach: zurück zur vorigen Station

## messung

> [Sonderton, Beamter: Amtliche Signal-Rausch-Abstands-Kontrollmessung. Bitte keine Geräusche erzeugen, da die Messung sonst möglicherweise wiederholt werden muss. 5 Rauschproben, Sonderton: Messung durchgeführt.]

- danach: zurück zur vorigen Station

## fehlverbindung

> [Knack, Relaisfeder, junger Bankmensch, empört: Herr Schnuppendrall! So geht das aber nicht! Also wir als Bank müssen schon ... Knack.]

- danach: zurück zur vorigen Station

## stoerungsdienst

> [Sonderton, Techniker: Fernmeldestörungsdienst Alsfeld. Einen Moment bitte, wir haben eine Störung bei Ihnen festgestellt, wir müssen einmal Messungen machen. Messtöne, Sonderton: Keine Störung, Ihr Gespräch wird jetzt fortgesetzt.]

- danach: zurück zur vorigen Station

## mitschnitt

> Guten Tag, dieses Gespräch wird aufgezeichnet. Wenn Sie damit nicht einverstanden sind, legen Sie bitte jetzt auf.

- danach: `haupt`

## warte_taste

> Einen Augenblick bitte. Ihr Anruf ist uns wichtig. *[Musik/Ton: freude]*

- danach: zurück zur vorigen Station

## warte_still

> Sind Sie noch da? Lassen Sie sich ruhig Zeit. Ihr Anruf ist uns wichtig. *[Musik/Ton: freude]*

- danach: zurück zur vorigen Station

## ende_zeit

> Sie haben heute sehr viel Geduld bewiesen. Unser Sprachdienst benötigt nun eine kleine Pause. Vielen Dank für das nette Gespräch, und auf Wiederhören.

- danach: **auflegen**
