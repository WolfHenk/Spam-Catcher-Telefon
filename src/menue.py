#!/usr/bin/env python3
"""Spam-Catcher-Telefon - Menuebaum. NUR DIESE DATEI AENDERN, danach ansagen.py laufen lassen.

Felder je Station:
  text       gesprochene Ansage
  tasten     {Taste: Zielstation}
  danach     naechste Station nach reiner Ansage (Tasten wirken dort nicht), HIER = zurueck zur Station davor
  jede       Zielstation fuer jede beliebige Taste
  fest       True: keine Taste wirkt
  klang      Musik nach dem Text (Name aus klang.py)
  zeit       True: nach dem Text folgt die Zeitansage
  aufnahme   fertige Aufnahme statt gesprochenem Text (8000 Hz, mono, 16 Bit)
  aufnehmen  Name: Jetzt wird der Anrufer wirklich aufgenommen, hoechstens frist Sekunden, Ende mit Raute oder Stille; leer = Ziel, wenn nichts zu hoeren war
  ablegen    True: die bis hierher aufgenommene Nachricht speichern
  abspielen  True: dem Anrufer seine letzte Aufnahme leiernd vorspielen
  ernst      True: hier zaehlen nur die genannten Tasten, alles andere wird ueberhoert
  eingabe    True: Antwort auf die Familienfrage; falsch, falsch_ende = Ziele bei falscher Antwort, falsch_ende nach dem dritten Mal
  frist      Sekunden Stille bis "schweigen" (sonst FRIST)
  schweigen  Zielstation bei Stille (sonst Warteschleife)
Ueberall gilt, wenn die Station es nicht selbst belegt: 0 = Hauptmenue, * = Schritt zurueck.
"""
HIER = "HIER"
FRIST = 10             # s Stille nach der Ansage, dann Warteschleife
MAX_GESPRAECH = 3600   # s, danach freundliches Ende
HEKTIK_TASTEN = 4      # so viele Tasten ...
HEKTIK_ZEIT = 2.5      # ... in so vielen Sekunden gelten als ungeduldig
HEKTIK = ["sorge_1", "sorge_2", "sorge_3", "wiegenlied"]  # bei jeder weiteren Ungeduld eins tiefer
ZUFALL, ZUFALL_ANTEIL, ZUFALL_PAUSE = "zufall", 0.15, 8     # Anteil der Tastendruecke, danach so viele Tasten Ruhe
OHNE_ZUFALL = {"haupt", "verwandt"}   # hier wird immer richtig verbunden
# Leitungsstoerungen: jede hoechstens EINMAL je Anruf. (Anteil der Anrufe, fruehestens, spaetestens in s nach Beginn)
STOERUNGEN = {"messung": (1.0, 240, 480), "fehlverbindung": (1.0, 240, 480), "stoerungsdienst": (1.0, 240, 480)}
STOERUNG_ABSTAND, STOERUNG_STREUUNG = 300, 180   # s Ruhe zwischen zwei Stoerungen, dazu bis zu so viele s nach Zufall
STOERUNG_NACHRUHE = 40                          # s Ruhe nach einer Station, die nicht gestoert werden darf
OHNE_STOERUNG = {"augenblick", "verbinden_frage", "verbinden_frage_nur", "ludwig", "falsch", "falsch_ende", "wiederhoeren", "durchstellen", "durchstellen_fehler", "nachricht", "nachricht_jetzt", "aufnahme_1", "bandsalat", "bandstoerung", "aufnahme_2", "kontrolle", "wiedergabe", "nachricht_leer", "nachricht_v", "aufnahme_v", "nachricht_danke_v", "nachricht_leer_v", "morse_ja", "landpartie", "erfrischt", "verwandt", "verwandt_ernst", "ende_zeit", "mitschnitt"}
VORWEG = None              # Station vor dem Hauptmenue; start.py setzt hier "mitschnitt", wenn aufgezeichnet und darauf hingewiesen wird
ZEIT_NUMMER = "023433881838"   # Telefonmuseum Telekom-Historik e.V., Bochum; nur mit ZEITANSAGE_MUSEUM=ja und TELEFON_FLATRATE=ja
START, UNBELEGT, STILLE, ENDE = "haupt", "warte_taste", "warte_still", "ende_zeit"

def m(text, _more=None, **t): return {"text": text, "tasten": {k[1:]: v for k, v in t.items()}, **(_more or {})}
def a(text, danach, **k): return {"text": text, "danach": danach, **k}

STATIONEN = {
 "haupt": m("Guten Tag, Sie sind mit dem automatischen Sprachdienst verbunden. Möchten Sie den Hausherrn sprechen, drücken Sie die Eins. Möchten Sie die Hausherrin sprechen, drücken Sie die Zwei. Für sonstige Anliegen drücken Sie die Drei. Sind Sie ein Verwandter, der eine sehr alte Rufnummer verwendet, drücken Sie die Vier. Führen Sie eine Meinungsumfrage durch, drücken Sie die Fünf. Mit der Null gelangen Sie jederzeit hierher zurück. Mit der Stern-Taste gelangen Sie einen Schritt zurück.",
    _1="herr", _2="frau", _3="sonstige", _4="verwandt", _5="sprache"),   # 5 = Umfrage: nur Scheinabfrage, fuehrt normal in den Irrgarten
 # --- Verwandte: ERNST GEMEINT, kurz halten, kein Labyrinth, danach wird aufgelegt
 "verwandt": m("Sind Sie wirklich mit uns verwandt und benutzen eine sehr alte Rufnummer von uns, drücken Sie die Eins. Wenn nicht, drücken Sie die Zwei.",
    _1="verwandt_ernst", _2="sonstige"),
 "verwandt_ernst": a("Schön, dass Sie anrufen. Diese Rufnummer verwenden wir nicht mehr. Bitte melden Sie sich auf einem anderen Weg bei uns, zum Beispiel per E-Mail oder mit einer Postkarte. Das ist ernst gemeint, wir freuen uns auf Ihre Nachricht, auf Wiederhören.", None, fest=True),
 # Nur mit NACHRICHTEN=ja (siehe nachrichten_an): echte, ernst gemeinte Aufnahme fuer Verwandte
 "augenblick": a("Einen Augenblick noch, bitte legen Sie nicht auf.", "nachricht_v", fest=True),
 "nachricht_v": a("Sie können uns jetzt gleich eine Nachricht hinterlassen. Ihre Nachricht wird aufgezeichnet. Bitte sprechen Sie nach dem Ton, und drücken Sie zum Schluss die Raute.", "aufnahme_v", klang="ton", fest=True),
 "aufnahme_v": a("", "nachricht_danke_v", aufnehmen="Verwandte", leer="nachricht_leer_v", frist=180),
 "nachricht_danke_v": a("Vielen Dank, Ihre Nachricht wurde gespeichert, auf Wiederhören.", None, ablegen=True),
 # Geheime Durchwahl (DURCHWAHL_CODE): Verwandte koennen sich verbinden lassen, wenn sie die Familienfrage beantworten
 "verbinden_frage": m("Einen Augenblick noch, bitte legen Sie nicht auf. Möchten Sie jetzt gleich persönlich mit uns verbunden werden, drücken Sie die Eins. Möchten Sie lieber eine Nachricht hinterlassen, drücken Sie die Zwei.",
    {"ernst": True, "schweigen": "nachricht_v"}, _1="ludwig", _2="nachricht_v"),
 "verbinden_frage_nur": m("Einen Augenblick noch, bitte legen Sie nicht auf. Möchten Sie jetzt gleich persönlich mit uns verbunden werden, drücken Sie die Eins. Möchten Sie das nicht, drücken Sie die Zwei.",
    {"ernst": True, "schweigen": "wiederhoeren"}, _1="ludwig", _2="wiederhoeren"),
 "ludwig": m("Dann geben Sie bitte jetzt ein, wann Uropa Ludwig zum ersten Mal Uroma Liesel seine Liebe gestanden hat. Bitte Tag, Monat und Jahr, jeweils mit zwei Ziffern.",
    {"eingabe": True, "falsch": "falsch", "falsch_ende": "falsch_ende", "frist": 20}),
 "falsch": a("Falsch, das war leider nicht die richtige Antwort.", "ludwig", fest=True),
 "falsch_ende": a("Das war leider wieder falsch. In unserer Familie kennt dieses Datum eigentlich jeder.", None, fest=True),
 "wiederhoeren": a("Vielen Dank für Ihren Anruf, auf Wiederhören.", None),
 "durchstellen": a("Vielen Dank, einen Augenblick bitte, Sie werden jetzt wirklich verbunden.", "durchstellen_fehler", fest=True),
 "durchstellen_fehler": a("Leider ist gerade niemand erreichbar. Bitte versuchen Sie es später noch einmal.", None, fest=True),
 "nachricht_leer_v": a("Wir haben leider nichts gehört. Bitte melden Sie sich auf einem anderen Weg bei uns, auf Wiederhören.", None),
 # --- Hausherr
 "herr": m("Sie möchten den Hausherrn sprechen. Ist Ihr Anliegen privat, drücken Sie die Eins. Ist Ihr Anliegen technisch, drücken Sie die Zwei. Möchten Sie lieber eine schriftliche Nachricht hinterlassen, drücken Sie die Drei. Gehören Sie zum Lehrkörper der zu unterrichtenden minderjährigen Person, die in diesem Hause wohnt, drücken Sie die Vier.",
    _1="sprache", _2="technik", _3="modem", _4="schule"),
 # Schule: Wer sich beschweren muss, wird abgekanzelt
 "schule": m("Schulische Angelegenheiten. Möchten Sie sich über die zu unterrichtende Person beschweren, drücken Sie die Eins. Möchten Sie etwas Erfreuliches mitteilen, drücken Sie die Zwei.",
    _1="schule_beschwerde", _2="schule_lob"),
 "schule_beschwerde": m("Der Hausherr geht davon aus, dass eine Lehrkraft, die sich beschweren muss, ihren Beruf verfehlt hat, weil sie sich beschweren muss. Stimmen Sie dem zu, drücken Sie die Eins. Möchten Sie sich auch darüber beschweren, drücken Sie die Zwei.",
    _1="schule_einsicht", _2="schule_note"),
 "schule_einsicht": a("Vielen Dank für Ihre Einsicht, sie wird im Zeugnis lobend erwähnt.", "schule_note"),
 "schule_note": m("Zur weiteren Bearbeitung benötigen wir Ihre Selbsteinschätzung. Bitte geben Sie sich über die Tastatur eine Schulnote von Eins bis Sechs.",
    _1="schule_zeugnis", _2="schule_zeugnis", _3="schule_zeugnis", _4="schule_zeugnis", _5="schule_zeugnis", _6="schule_zeugnis"),
 "schule_zeugnis": a("Vielen Dank, Ihre Note wurde um eine Stufe herabgesetzt, da Sie die Aufgabe nicht selbstständig gelöst haben. Bitte wiederholen Sie die Klasse.", "herr"),
 "schule_lob": a("Das ist erfreulich. Bitte teilen Sie es der zu unterrichtenden Person selbst mit. Sie hört so etwas viel zu selten.", "herr"),
 "technik": m("Bitte wählen Sie das Fachgebiet. Für Elektrotechnik drücken Sie die Eins. Für Informationstechnik die Zwei. Für Rundfunktechnik die Drei. Für Automatisierungstechnik die Vier. Für Telegrafie drücken Sie die Fünf.",
    _1="elektro", _2="informatik", _3="rundfunk", _4="automation", _5="morse"),
 "elektro": m("Sie haben Elektrotechnik gewählt. Betrifft Ihr Anliegen Gleichstrom, drücken Sie die Eins. Betrifft es Wechselstrom, drücken Sie die Zwei.",
    _1="sprache", _2="wechselstrom"),
 "wechselstrom": m("Sie haben Wechselstrom gewählt. Für Einphasenwechselstrom drücken Sie die Eins. Für Dreiphasenwechselstrom drücken Sie die Drei. Die Zwei ist nicht belegt.",
    _1="sprache", _3="sprache"),
 "informatik": m("Informationstechnik. Betrifft Ihr Anliegen ein Gerät, das eingeschaltet ist, drücken Sie die Eins. Ist das Gerät ausgeschaltet, drücken Sie die Zwei. Rufen Sie wegen eines Problems an, das nicht Sie, sondern angeblich wir haben, drücken Sie die Drei.",
    _1="sprache", _2="sprache", _3="fernwartung"),
 "fernwartung": m("Vielen Dank für Ihre Aufmerksamkeit. Betrifft das Problem einen Computer, den wir besitzen, drücken Sie die Eins. Betrifft es einen Computer, den wir nicht besitzen, drücken Sie die Zwei. Betrifft es Ihren eigenen Computer, drücken Sie die Drei.",
    _1="sprache", _2="angebot", _3="technik"),
 "rundfunk": m("Sie haben Rundfunktechnik gewählt. Für den Empfang drücken Sie die Eins. Für das Senden drücken Sie die Zwei.", _1="wellen", _2="wellen"),
 "wellen": m("Bitte wählen Sie den Wellenbereich. Für Langwelle drücken Sie die Eins. Für Mittelwelle drücken Sie die Zwei. Für Kurzwelle drücken Sie die Drei. Für eine Wellenlänge, die Ihnen persönlich angenehm ist, die Vier.",
    _1="sprache", _2="sprache", _3="sprache", _4="sprache"),
 "automation": m("Automatisierungstechnik. Möchten Sie mit einem Menschen über Automaten sprechen, drücken Sie die Eins. Möchten Sie mit einem Automaten über Menschen sprechen, drücken Sie die Zwei.",
    _1="sprache", _2="sprache"),
 # Morse: beliebig oft waehlbar, beide Wege bleiben im Technik-Abteil. Der Klartext wird nie angesagt (Text in klang.py)
 "morse": m("Sie haben Telegrafie gewählt. Verstehen Sie Morsezeichen, drücken Sie die Eins. Verstehen Sie keine Morsezeichen, drücken Sie die Zwei.",
    _1="morse_ja", _2="morse_nein"),
 "morse_ja": a("Das ist sehr gut, bitte schreiben Sie jetzt mit.", "technik", klang="morse"),
 "morse_nein": a("Eine fernmeldetechnische Verständigung auf diesem Wege ist somit nicht möglich.", "technik"),
 # --- Hausherrin
 "frau": m("Sie möchten die Hausherrin sprechen. Gehören Sie zu den Freunden oder Bekannten, drücken Sie die Eins. Rufen Sie für ein Kaufhaus oder einen Supermarkt an, drücken Sie die Zwei. Für Masseure und Callboys die Drei. Für alle sonstigen Anrufer die Vier.",
    _1="freunde", _2="kaufhaus", _3="dienstleistung", _4="frau_a"),
 "freunde": m("Freunde und Bekannte. Kennen Sie die Hausherrin persönlich, drücken Sie die Eins. Kennt die Hausherrin Sie persönlich, drücken Sie die Zwei. Trifft beides zu, drücken Sie die Drei.",
    _1="frau_a", _2="frau_a", _3="frau_a"),
 "kaufhaus": m("Kaufhäuser und Supermärkte. Betrifft Ihr Anruf eine Bestellung, drücken Sie die Eins. Betrifft er eine Bestellung, die noch nicht aufgegeben wurde, drücken Sie die Zwei.",
    _1="frau_a", _2="frau_a"),
 "dienstleistung": m("Hier ist die Abteilung für Masseure und Callboys. Bieten Sie medizinische Massagen an, drücken Sie die Eins. Bieten Sie besondere Dienstleistungen an, drücken Sie die Zwei.",
    _1="massage", _2="besondere"),
 "massage": m("Sie haben medizinische Massagen gewählt. Liegt Ihnen ein Rezept vor, drücken Sie die Eins. Liegt Ihnen kein Rezept vor, drücken Sie die Zwei.",
    _1="massage_kasse", _2="massage_kasse"),
 "massage_kasse": m("Rechnen Sie mit der gesetzlichen Krankenkasse ab, drücken Sie die Eins. Rechnen Sie mit einer privaten Krankenkasse ab, drücken Sie die Zwei. Sind Sie selbst verspannt, drücken Sie die Drei.",
    _1="frau_a", _2="frau_a", _3="sorge_1"),
 # Augenzwinkernd, aber unverfaenglich; nach dem Termin ist schlagartig Schluss
 "besondere": m("Sie haben besondere Dienstleistungen gewählt. Ihr Hausbesuch ist bereits bei uns vorgemerkt. Sind Sie bereits unterwegs, drücken Sie die Eins. Müssen Sie sich erst noch umziehen, drücken Sie die Zwei.",
    _1="besondere_art", _2="besondere_art"),
 "besondere_art": m("Bitte bringen Sie Ihre Arbeitskleidung mit. Für Leder drücken Sie die Eins. Für ausgefallenere Vorlieben drücken Sie die Zwei. Sind Sie in beiden Fachrichtungen ausgebildet, drücken Sie die Drei.",
    _1="besondere_leder", _2="besondere_vorlieben", _3="besondere_vorlieben"),
 "besondere_leder": m("Sie haben sich für Leder entschieden. Für glattes Leder drücken Sie die Eins. Für Wildleder drücken Sie die Zwei. Bitte beachten Sie in beiden Fällen die Pflegehinweise.",
    _1="besondere_termin", _2="besondere_termin"),
 "besondere_vorlieben": m("Sie haben ausgefallenere Vorlieben gewählt. Bringen Sie Ihr eigenes Werkzeug mit, drücken Sie die Eins. Erwarten Sie, dass es gestellt wird, drücken Sie die Zwei.",
    _1="besondere_termin", _2="besondere_termin"),
 "besondere_termin": m("Vielen Dank, wir haben uns alle Einzelheiten notiert. Können Sie heute Abend, drücken Sie die Eins. Können Sie den ganzen Abend, drücken Sie die Zwei.",
    _1="verzogen", _2="verzogen"),
 "frau_a": m("Zur eindeutigen Zuordnung: Meinen Sie die Hausherrin dieses Hauses, drücken Sie die Eins. Meinen Sie die Hausherrin eines anderen Hauses, drücken Sie die Zwei.",
    _1="verzogen", _2="frau"),
 "verzogen": a("Die Hausherrin wohnt hier nicht mehr. Bitte erfragen Sie die Telefonnummer bei ihr persönlich und aktualisieren Sie Ihre Unterlagen. Sie werden nun mit dem Hauptmenü verbunden.", "haupt"),
 # --- Sonstige Anliegen
 "sonstige": m("Sonstige Anliegen. Möchten Sie etwas verkaufen, drücken Sie die Eins. Möchten Sie nichts verkaufen, aber ein Angebot unterbreiten, drücken Sie die Zwei. Trifft nichts davon zu, drücken Sie die Drei. Möchten Sie eine schriftliche Nachricht hinterlassen, drücken Sie die Vier.",
    _1="angebot", _2="angebot", _3="sprache", _4="modem"),
 "modem": a("Sie möchten eine schriftliche Nachricht hinterlassen. Das machen wir sehr gern, bitte schalten Sie jetzt Ihr Modem ein. Die Verbindung wird aufgebaut.", "modem_weg", klang="modem"),
 "modem_weg": a("Wir bedauern sehr, dass Ihr Modem nicht geantwortet hat. Es muss jetzt mit der Sprache weitergehen.", "sprache"),
 # Nur mit NACHRICHTEN=ja (siehe nachrichten_an): wird wirklich aufgenommen, aber mit Tonbandkassette
 "nachricht": a("Dann zeichnen wir Ihre Nachricht jetzt auf. Warten Sie bitte ein paar Sekunden, ich muss noch die Tonbandkassette wechseln.", "nachricht_jetzt", klang="kassette", fest=True),
 "nachricht_jetzt": a("So, das hätten wir. Bitte sprechen Sie jetzt, und drücken Sie zum Schluss die Raute.", "aufnahme_1", klang="ton", fest=True),
 "aufnahme_1": a("", "bandsalat", aufnehmen="Nachricht", leer="nachricht_leer", frist=20),
 "bandsalat": a("", "bandstoerung", klang="bandsalat", fest=True),
 "bandstoerung": a("Halt, Moment bitte, wir haben eine technische Störung. Das Band hat sich leider im Gerät verheddert. Bitte sprechen Sie Ihre Nachricht erneut auf.", "aufnahme_2", klang="ton", fest=True),
 "aufnahme_2": a("", "kontrolle", aufnehmen="Nachricht", leer="nachricht_leer", frist=180),
 "kontrolle": a("Vielen Dank, Ihre Nachricht wurde gespeichert. Zur Kontrolle spielen wir sie Ihnen noch einmal vor.", "wiedergabe", ablegen=True, fest=True),
 "wiedergabe": a("", "wiedererkannt", abspielen=True, fest=True),
 "wiedererkannt": m("Haben Sie sich wiedererkannt, drücken Sie die Eins. Klingen Sie sonst anders, drücken Sie die Zwei.", _1="sprache", _2="stimmbruch"),
 "stimmbruch": a("Das tut uns leid. Bitte lassen Sie Ihre Stimme gelegentlich von einem Fachbetrieb überprüfen. Es muss jetzt mit der Sprache weitergehen.", "sprache"),
 "nachricht_leer": a("Wir haben leider nichts gehört. Vermutlich war die Kassette falsch herum eingelegt. Es muss jetzt mit der Sprache weitergehen.", "sprache"),
 "angebot": m("Ihr Angebot ist uns wichtig. Ist es nur heute gültig, drücken Sie die Eins. War es bereits gestern nur heute gültig, drücken Sie die Zwei.",
    _1="sprache", _2="sprache"),
 # --- "Spracherkennung": hoert nicht zu, versteht immer das Gegenteil. Hier ist die Null = Nein
 "sprache": m("Damit wir Sie besser verstehen, nutzen wir eine moderne Spracherkennung. Möchten Sie fortfahren? Bitte sagen Sie nach dem Ton laut und deutlich Ja oder Nein.",
    {"klang": "ton", "frist": 5, "schweigen": "sprache_taste"}, _0="verstanden_ja", _1="verstanden_nein"),
 "sprache_taste": m("Vielen Dank für Ihre Antwort. Haben Sie Ja gesagt, dann drücken Sie bitte die Eins. Haben Sie Nein gesagt, dann drücken Sie bitte die Null.",
    _1="verstanden_nein", _0="verstanden_ja"),
 "verstanden_nein": m("Ich habe Nein verstanden, meinen Sie das wirklich so? Für Ja drücken Sie bitte die Eins. Für Nein drücken Sie bitte die Null.",
    _1="doppelt", _0="verstanden_ja"),
 "verstanden_ja": m("Ich habe Ja verstanden. Meinen Sie das wirklich so? Für Ja drücken Sie bitte die Eins. Für Nein drücken Sie bitte die Null.",
    _1="doppelt", _0="verstanden_nein"),
 "doppelt": m("Sie haben bestätigt, dass Sie das wirklich so meinen. Möchten Sie diese Bestätigung bestätigen, drücken Sie die Eins. Möchten Sie es lieber noch einmal laut sagen, drücken Sie die Null.",
    _1="angekuendigt", _0="sprache"),
 # --- Endstufen
 "angekuendigt": m("Vielen Dank für Ihre Antwort. Haben Sie diesen Anruf angekündigt, drücken Sie die Eins. Haben Sie ihn nicht angekündigt, drücken Sie die Zwei. Möchten Sie ihn hiermit ankündigen, drücken Sie die Drei.",
    _1="parkplatz", _2="parkplatz", _3="parkplatz"),
 "parkplatz": m("Benötigen Sie für die Dauer des Gesprächs einen Parkplatz, drücken Sie die Eins. Benötigen Sie keinen Parkplatz, drücken Sie die Zwei. Stehen Sie bereits, drücken Sie die Drei.",
    _1="rufnummer", _2="rufnummer", _3="rufnummer"),
 "rufnummer": m("Ihre Rufnummer wird geprüft. Ist Ihre Rufnummer unbekannt, drücken Sie die Eins. Ist Ihre Rufnummer nicht bekannt, drücken Sie die Zwei. Ist Ihnen der Unterschied nicht bekannt, drücken Sie die Drei.",
    _1="gewissen", _2="gewissen", _3="unterschied"),
 "unterschied": a("Der Unterschied zwischen einer unbekannten und einer nicht bekannten Rufnummer ist uns ebenfalls nicht bekannt. Vielen Dank für Ihre Ehrlichkeit.", "gewissen"),
 "gewissen": m("Bitte bestätigen Sie, dass Sie alle Angaben nach bestem Wissen und Gewissen gemacht haben. Für bestes Wissen drücken Sie die Eins. Für bestes Gewissen drücken Sie die Zwei. Beides gleichzeitig ist aus technischen Gründen nicht möglich.",
    _1="auswahl", _2="auswahl"),
 "auswahl": m("Ihre Auswahl liegt vor. Möchten Sie die Auswahl bestätigen, drücken Sie die Eins. Möchten Sie die Auswahl korrigieren, drücken Sie die Zwei. Möchten Sie die Auswahl überprüfen, drücken Sie die Drei.",
    _1="zufrieden", _2="korrektur", _3="pruefung"),
 "korrektur": a("Zur Korrektur Ihrer Auswahl beginnen Sie bitte von vorn.", "haupt"),
 "pruefung": a("Ihre Auswahl wurde überprüft. Es liegt eine Auswahl vor.", "auswahl"),
 "zufrieden": m("Vielen Dank für Ihre Geduld. Bevor es weitergeht: Wie zufrieden waren Sie bisher mit unserem Sprachdienst? Für zufrieden drücken Sie die Eins. Für sehr zufrieden drücken Sie die Zwei. Weitere Antworten sind nicht vorgesehen.",
    _1="abschluss", _2="abschluss"),
 "abschluss": a("Vielen Dank für Ihre Bewertung. Ihre Angaben sind vollständig. Sie werden jetzt mit dem Hausherrn verbunden.", "hallo", klang="freiton"),
 "hallo": a("[Aufnahme Hausherr: Hallo? Hallo, ich höre nichts. Hallo?]", "hallo_weg", aufnahme="aufnahme_hallo.wav"),
 "hallo_weg": a("Die Verbindung wurde leider getrennt. Da seit Ihrer ersten Angabe einige Zeit vergangen ist, müssen wir Ihre Angaben aus Gründen der Aktualität noch einmal aufnehmen.", "haupt"),
 # --- Ungeduld. Der Anrufer erfaehrt nie, warum er hier ist
 "sorge_1": m("Einen Moment bitte. Sie wirken ein wenig angespannt, und das ist nicht gut für die Gesundheit. Atmen Sie einmal ganz ruhig ein, und jetzt ganz langsam wieder aus. Sie sollten wirklich einmal nachsehen, ob Ihr Blutdruck noch in Ordnung ist. Möchten Sie die Telefonnummer des nächsten Arztes, drücken Sie die Eins. Möchten Sie zuerst über Ihren Blutdruck sprechen, drücken Sie die Zwei.",
    _1="arzt", _2="blutdruck"),
 "arzt": m("Das ist eine gute Entscheidung. Benötigen Sie einen Arzt in Ihrer Nähe, drücken Sie die Eins. Benötigen Sie einen Arzt in unserer Nähe, drücken Sie die Zwei. Bei ernsten Beschwerden legen Sie bitte auf und wählen Sie die Eins, Eins, Zwei.",
    _1="arzt_nah", _2="arzt_nah"),
 "arzt_nah": a("Die Telefonnummer des nächsten Arztes erhalten Sie in der Praxis des nächsten Arztes. Bitte fragen Sie dort freundlich nach. Wir bleiben so lange bei Ihnen.", "blutdruck"),
 "blutdruck": m("Möchten Sie Ihren Blutdruck jetzt messen, drücken Sie die Eins. Möchten Sie ihn gemeinsam mit uns messen, drücken Sie die Zwei. Kennen Sie Ihren Blutdruck bereits, drücken Sie bitte den oberen Wert.",
    _1="messen", _2="messen", _3="messen", _4="messen", _5="messen", _6="messen", _7="messen", _8="messen", _9="messen"),
 "messen": a("Das ist sehr gut, bitte setzen Sie sich bequem hin, und sprechen Sie während der Messung nicht. Die Messung beginnt jetzt.", "gemessen", klang="freude"),
 "gemessen": m("Vielen Dank, leider konnten wir durch das Telefon keinen Wert ablesen. Fühlen Sie sich trotzdem besser, drücken Sie die Eins. Möchten Sie die Messung wiederholen, drücken Sie die Zwei.",
    _1="erholt", _2="messen"),
 "erholt": a("Das freut uns sehr, dann können wir jetzt ganz in Ruhe noch einmal von vorn beginnen.", "haupt"),
 "sorge_2": m("Wir machen uns ein wenig Sorgen um Sie. Haben Sie heute schon genug getrunken? Wenn ja, drücken Sie die Eins. Wenn nein, holen Sie sich bitte ein Glas Wasser, wir warten gern, und drücken Sie dann die Zwei.",
    {"frist": 20}, _1="spaziergang", _2="spaziergang"),
 "spaziergang": m("Das ist schön, denn auch ein kleiner Spaziergang kann Wunder wirken. Möchten Sie jetzt spazieren gehen, drücken Sie die Eins. Möchten Sie lieber sitzen bleiben und an einen Spaziergang denken, drücken Sie die Zwei.",
    _1="landpartie", _2="wiegenlied"),
 "landpartie": a("Dann gehen wir jetzt gemeinsam ein Stück spazieren. Atmen Sie tief durch, und genießen Sie die Ruhe.", "erfrischt", klang="natur"),
 "erfrischt": a("So, jetzt fühlen Sie sich sicher besser. Dann können wir ja ganz in Ruhe noch einmal von vorn beginnen.", "haupt"),
 "sorge_3": m("Ach, Sie Ärmster, Sie hatten sicher einen schweren Tag. Möchten Sie uns davon erzählen, drücken Sie die Eins, und sprechen Sie nach dem Ton. Möchten Sie lieber ein wenig zur Ruhe kommen, drücken Sie die Zwei.",
    _1="erzaehlen", _2="wiegenlied"),
 "erzaehlen": m("Wir hören Ihnen zu.", {"klang": "ton", "frist": 20, "schweigen": "erzaehlt"}, _1="erzaehlt"),
 "erzaehlt": a("Das haben Sie sehr schön gesagt. Jetzt ruhen Sie sich erst einmal aus.", "wiegenlied"),
 "wiegenlied": {"text": "Lehnen Sie sich zurück, und schließen Sie die Augen. Wir spielen Ihnen eine kleine Melodie.", "klang": "wiegenlied", "jede": "zeitfrage", "frist": 2, "schweigen": "erholt"},
 "zeitfrage": {"text": "Oh, haben Sie etwa keine Zeit?", "zeit": True, "jede": "zeitansage", "frist": 20, "schweigen": "zeit_gut"},
 "zeitansage": {"text": "", "zeit": True, "jede": "zeitansage", "frist": 20, "schweigen": "zeit_gut"},
 "zeit_gut": a("Sie wissen jetzt, wie viel Uhr es ist. Das ist gut. Wir leiten Sie jetzt zum Hauptmenü zurück.", "haupt"),
 # --- kommt zufaellig statt der gewaehlten Station
 "zufall": a("Ich konnte Ihre Eingabe leider nicht verstehen. Wir leiten Sie jetzt zu einem zufälligen Gesprächspartner weiter. Bitte haben Sie einen Augenblick Geduld.", "beschwerde", klang="freiton"),
 "beschwerde": a("Es tut uns sehr leid. Unser Beschwerdemanagement ist leider nicht am Platz.", HIER),
 # --- Leitungsstoerungen: unterbrechen das Gespraech, reagieren auf keine Taste (fest), danach geht es an derselben Stelle weiter
 "messung": a("[Sonderton, Beamter: Amtliche Signal-Rausch-Abstands-Kontrollmessung. Bitte keine Geräusche erzeugen, da die Messung sonst möglicherweise wiederholt werden muss. 5 Rauschproben, Sonderton: Messung durchgeführt.]", HIER, aufnahme="messung.wav", fest=True),
 "fehlverbindung": a("[Knack, Relaisfeder, junger Bankmensch, empört: Herr Schnuppendrall! So geht das aber nicht! Also wir als Bank müssen schon ... Knack.]", HIER, aufnahme="fehlverbindung.wav", fest=True),
 "stoerungsdienst": a("[Sonderton, Techniker: Fernmeldestörungsdienst Alsfeld. Einen Moment bitte, wir haben eine Störung bei Ihnen festgestellt, wir müssen einmal Messungen machen. Messtöne, Sonderton: Keine Störung, Ihr Gespräch wird jetzt fortgesetzt.]", HIER, aufnahme="stoerungsdienst.wav", fest=True),
 "mitschnitt": a("Guten Tag, dieses Gespräch wird aufgezeichnet. Wenn Sie damit nicht einverstanden sind, legen Sie bitte jetzt auf.", "haupt"),
 # --- Warteschleifen und Ende
 "warte_taste": a("Einen Augenblick bitte. Ihr Anruf ist uns wichtig.", HIER, klang="freude"),
 "warte_still": a("Sind Sie noch da? Lassen Sie sich ruhig Zeit. Ihr Anruf ist uns wichtig.", HIER, klang="freude"),
 "ende_zeit": a("Sie haben heute sehr viel Geduld bewiesen. Unser Sprachdienst benötigt nun eine kleine Pause. Vielen Dank für das nette Gespräch, und auf Wiederhören.", None),
}
# Bausteine der Zeitansage
def _z(n, eins, wort): return f"{eins} {wort}" if n == 1 else f"{n} {wort}"
ZEIT = {"z_start": "Beim nächsten Ton ist es",
 **{f"z_h{h}": ("ein Uhr" if h == 1 else f"{h} Uhr") for h in range(24)},
 **{f"z_m{i}": ("eine Minute" if i == 1 else f"{i} Minuten") for i in range(60)},
 **{f"z_s{s}": f"und {s} Sekunden" for s in range(0, 60, 10)}}

def einschalten(nachrichten, durchwahl):
    """Nachrichten: Verwandte ernst gemeint, andere nach dem Modem mit Tonbandkassette. Durchwahl: Familienfrage, dann echtes Telefon"""
    S = STATIONEN; ernst = "nachricht_v" if nachrichten else None
    S["verwandt_ernst"]["danach"] = ("verbinden_frage" if nachrichten else "verbinden_frage_nur") if durchwahl else "augenblick" if nachrichten else None
    S["falsch_ende"]["danach"] = S["durchstellen_fehler"]["danach"] = ernst; S["modem_weg"]["danach"] = "nachricht" if nachrichten else "sprache"

def pruefen():
    S, f = STATIONEN, []
    def ziele(s): return [z for z in [*s.get("tasten", {}).values(), s.get("danach"), s.get("jede"), s.get("schweigen"), s.get("leer"), s.get("falsch"), s.get("falsch_ende")] if z and z != HIER]
    for n, s in S.items():
        f += [f"{n}: Ziel {z} fehlt" for z in ziele(s) if z not in S]
        f += [f"{n}: Taste {k} unzulaessig" for k in s.get("tasten", {}) if k not in set("0123456789")]
        if sum(k in s for k in ("tasten", "danach", "jede")) != 1: f.append(f"{n}: genau eins von tasten/danach/jede")
    if f: return f
    da, offen = set(), [START, UNBELEGT, STILLE, ENDE, ZUFALL, *STOERUNGEN, "mitschnitt", "durchstellen", "nachricht", "augenblick", "verbinden_frage", "verbinden_frage_nur", *HEKTIK]
    while offen:
        n = offen.pop()
        if n not in da: da.add(n); offen += ziele(S[n])
    f += [f"{n}: nicht erreichbar" for n in S if n not in da]
    for n in S:   # Ansagen ohne Eingabe duerfen nicht im Kreis laufen
        weg, x = [], n
        while x in S and "danach" in S[x]:
            if x in weg: f.append(f"{n}: Ansageschleife"); break
            weg.append(x); x = S[x]["danach"]
    return f

if __name__ == "__main__":
    f = pruefen(); print("\n".join(f) or f"OK: {len(STATIONEN)} Stationen"); raise SystemExit(bool(f))
