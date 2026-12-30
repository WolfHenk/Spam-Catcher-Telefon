#!/usr/bin/env python3
"""Prueft die Logik ohne Telefon: jede Taste jeder Station, Stille, Ungeduld, Zeitansage, Dauerlauf."""
import random, menue as M
from steuerung import Ablauf
S = M.STATIONEN
class P:
    def __init__(s, zufall=lambda: 1): s.spur, s.aus, s.t = [], False, 0.0; s.a = Ablauf(lambda n: (s.spur.append(n), 10)[1], lambda: setattr(s, "aus", True), zufall); s.a.start(0); s.a.geplant = []
    def auf(s, n): s.a.weg = ["technik"]; s.a.zu(n, s.t); s.spur.clear(); return s
    def druck(s, k, nach=3): s.t += nach; s.a.taste(k, s.t); return s
    def still(s): s.t = s.a.wann; s.a.faellig(s.t); return s
n = 0
def soll(ist, erwartet, was):
    global n; n += 1; assert ist == erwartet, f"{was}: ist {ist}, soll {erwartet}"
for st, s in S.items():
    for k in "0123456789*#":
        w = [s["danach"]] if "aufnehmen" in s and k == "#" else [s["jede"]] if "jede" in s else ["falsch"] if "eingabe" in s else [] if "danach" in s or s.get("fest") or s.get("ernst") and k not in s["tasten"] else [s["tasten"].get(k) or {"0": M.START, "*": M.START if st == M.START else "technik"}.get(k, M.UNBELEGT)]
        soll(P().auf(st).druck(k).spur, w, f"{st} Taste {k}")
    if "danach" not in s: soll(P().auf(st).still().spur, ["falsch"] if "eingabe" in s else [s.get("schweigen", M.STILLE)], f"{st} Stille")
    elif s["danach"] is None: soll(P().auf(st).still().aus, True, f"{st} legt auf")
# Nachricht hinterlassen: Haemmern bricht nichts ab, Raute und Zeitablauf beenden die Aufnahme, ohne Ton geht es zu "leer"; aus = alter Weg
soll(S["modem_weg"]["danach"], "sprache", "Nachrichten aus"); soll(S["verwandt_ernst"]["danach"], None, "Nachrichten aus")
for st in ("aufnahme_1", "aufnahme_2", "aufnahme_v"):
    soll(P().auf(st).still().spur, [S[st]["danach"]], f"{st} Zeit"); p = P().auf(st); [p.druck(k, .2) for k in "1230987"]; soll(p.spur, [], f"{st} Haemmern")
    p = P().auf(st); p.a.gehoert = lambda: False; soll(p.druck("#").spur, [S[st]["leer"]], f"{st} leer")
M.einschalten(True, ""); soll(M.pruefen(), [], "Menue mit Nachrichten")
p = P().auf("verwandt_ernst"); [p.druck(k, .2) for k in "123456"]; soll(p.spur, [], "Verwandte werden nicht gequaelt"); soll(p.still().still().still().druck("#").still().aus, True, "Verwandte: Nachricht, dann auflegen"); soll(p.spur, ["augenblick", "nachricht_v", "aufnahme_v", "nachricht_danke_v"], "Weg der Verwandten")
p = P().auf("modem_weg"); [p.still() for _ in range(9)]; soll(p.spur, ["nachricht", "nachricht_jetzt", "aufnahme_1", "bandsalat", "bandstoerung", "aufnahme_2", "kontrolle", "wiedergabe", "wiedererkannt"], "Weg mit Bandsalat")
M.einschalten(False, "")
# Geheime Durchwahl: Weg der Verwandten, Antwort langsam und schnell, waehrend und nach der Ansage; der Code wirkt nur bei der Familienfrage
def D(code="010203"): p = P(); p.a.code = code; p.a.verbinden = lambda: p.spur.append("VERBINDEN"); return p
for an in (True, False):
    M.einschalten(an, "010203"); soll(M.pruefen(), [], "Menue mit Durchwahl"); frage = "verbinden_frage" if an else "verbinden_frage_nur"; ernst = ["nachricht_v"] if an else []
    for tempo in (.2, 1.5, 9):
        p = D().auf("verwandt_ernst").still(); [p.druck(k, .3) for k in "9870*#54"]; p.druck("1"); [p.druck(k, tempo) for k in "010203"]
        soll(p.spur, [frage, "ludwig", "durchstellen"], f"richtige Antwort {an} {tempo}"); [p.druck("5", .2) for _ in range(9)]; soll(p.still().spur[-2:], ["durchstellen", "VERBINDEN"], "verbinden")
        p.still().still(); soll((p.spur[4:], p.aus), (["durchstellen_fehler", *ernst], not an), "niemand da")
    p = D().auf("ludwig"); [p.druck(k) for k in "99*010203"]; soll(p.spur, ["durchstellen"], "Stern faengt von vorn an")
    p = D().auf("ludwig")
    for _ in range(3): [p.druck(k, .3) for k in "010204"]; p.still()
    soll((p.spur, p.aus), (["falsch", "ludwig", "falsch", "ludwig", "falsch_ende", *ernst], not an), "drei falsche Antworten")
    soll(D().auf("ludwig").still().spur, ["falsch"], "keine Antwort"); p = D().auf("ludwig"); [p.druck(k) for k in "0102#"]; soll(p.spur, ["falsch"], "zu kurz")
    p = D().auf("ludwig"); p.a.geplant = [(p.t, "messung")]; p.a.faellig(p.t); soll(p.spur, [], "Familienfrage ohne Stoerung")
    soll(D().auf(frage).druck("2").spur, ["nachricht_v" if an else "wiederhoeren"], "lieber nicht"); soll(D().auf(frage).still().spur, ["nachricht_v" if an else "wiederhoeren"], "keine Wahl")
    for wo in S:
        if wo != "ludwig": p = D().auf(wo); [p.druck(k, .3) for k in "010203"]; soll("durchstellen" in p.spur[:1] or wo != frage and "durchstellen" in p.spur, False, f"keine Durchwahl in {wo}")
p = D("").auf("ludwig"); p.druck("#"); soll(p.spur, ["falsch"], "ohne Code nie verbunden"); M.einschalten(False, "")
# Stern geht den gegangenen Weg zurueck; Warteschleife fuehrt an dieselbe Stelle
p = P()
for k in "122***": p.druck(k)
soll(p.spur, ["haupt", "herr", "technik", "informatik", "technik", "herr", "haupt"], "Stern")
soll(P().auf("parkplatz").druck("9").still().spur, [M.UNBELEGT, "parkplatz"], "unbelegt")
# Doppelt gemeldeter Tastendruck zaehlt einmal, zweimal gedrueckt zaehlt zweimal
soll(P().druck("1").druck("1", .055).spur, ["haupt", "herr"], "doppelt gemeldet"); soll(P().druck("1").druck("1", .3).spur, ["haupt", "herr", "sprache"], "zweimal gedrueckt")
# Verwandte werden nicht gequaelt
soll(P(lambda: 0).druck("4").druck("1").still().spur, ["haupt", "verwandt", "verwandt_ernst"], "Verwandte")
p = P().auf("verwandt_ernst"); [p.druck("5", .2) for _ in range(20)]; soll((p.spur, p.still().aus), ([], True), "Verwandte, Haemmern")
# Ungeduld: viermal schnell, jedes Mal tiefer, Rest des Gehaemmers wird verschluckt
p = P().auf("parkplatz")
for stufe in M.HEKTIK:
    p.spur.clear(); [p.druck("9", 5 if i == 0 else .3) for i in range(12)]; soll([x for x in p.spur if x != M.UNBELEGT], [stufe], f"Ungeduld {stufe}")
p.spur.clear(); p.druck("9"); p.druck("9", .2); p.druck("9", .2)
soll(p.spur, ["zeitfrage", "zeitansage", "zeitansage"], "Tippen im Wiegenlied")
soll(p.still().still().spur[-2:], ["zeit_gut", "haupt"], "20 s Ruhe"); soll(p.a.tiefe, 0, "Ungeduld zurueckgesetzt")
# Messung: unterbricht, reagiert auf nichts, kehrt zurueck, kommt nur einmal; Verwandte und Wiegenlied bleiben verschont
p = P().auf("parkplatz"); p.a.geplant = [(5, "messung")]; p.t = 5; p.a.faellig(5); [p.druck("9", .2) for _ in range(12)]
soll(p.spur, ["messung"], "Messung unbeirrt"); soll(p.still().spur, ["messung", "parkplatz"], "Messung zurueck"); soll(p.a.geplant, [], "nur einmal")
for st in ("verwandt", "wiegenlied", "zeitansage"):
    p = P().auf(st); p.a.geplant = [(5, "messung")]; p.t = 5; p.a.faellig(5); soll((p.spur, p.a.geplant), ([], [(20, "messung")]), f"Messung verschoben bei {st}")
# Beide Stoerungen: nie uebereinander, mindestens STOERUNG_ABSTAND dazwischen, jede einmal
p = P().auf("parkplatz"); p.a.geplant = [(5, "fehlverbindung"), (6, "messung")]; p.t = 5; p.a.faellig(5)
soll(p.spur, ["fehlverbindung"], "erst die eine"); soll(p.a.geplant[0][0] >= p.a.wann + M.STOERUNG_ABSTAND, True, "Abstand"); soll(p.still().spur, ["fehlverbindung", "parkplatz"], "Fehlverbindung zurueck")
p.t = p.a.geplant[0][0]; p.a.wann = p.t + 5; p.a.faellig(p.t); soll(p.spur[-1], "messung", "dann die andere"); soll(p.a.geplant, [], "beide verbraucht")
# Morse: wiederholt waehlbar, beide Wege bleiben bei der Technik, Stoerungen warten das Morsen ab; Masseure landen bei "verzogen"
p = P().auf("technik"); [p.druck(k) for k in "51"]; p.still(); [p.druck(k) for k in "52"]; p.still(); [p.druck(k) for k in "51"]
soll(p.still().spur, ["morse", "morse_ja", "technik", "morse", "morse_nein", "technik", "morse", "morse_ja", "technik"], "Morse")
p = P().auf("morse_ja"); p.a.geplant = [(5, "messung")]; p.t = 5; p.a.faellig(5); soll((p.spur, p.a.geplant), ([], [(20, "messung")]), "Messung wartet auf Morse")
p = P().auf("frau"); [p.druck(k) for k in "3111"]; soll(p.spur, ["dienstleistung", "massage", "massage_kasse", "frau_a"], "Masseure")
p = P().auf("frau"); [p.druck(k) for k in "321122"]; soll(p.still().spur, ["dienstleistung", "besondere", "besondere_art", "besondere_leder", "besondere_termin", "verzogen", "haupt"], "Callboys")
p = P().auf("herr"); [p.druck(k) for k in "411"]; p.still(); p.druck("3"); soll(p.still().spur, ["schule", "schule_beschwerde", "schule_einsicht", "schule_note", "schule_zeugnis", "herr"], "Schule")
p = P().auf("schule"); p.a.geplant = [(5, "stoerungsdienst")]; p.t = 5; p.a.faellig(5); p.druck("9"); soll(p.still().spur, ["stoerungsdienst", "schule"], "Stoerungsdienst")
# Zufall und Rueckkehr
p = P(lambda: 0).auf("parkplatz"); p.a.ruhe = 0; soll(p.druck("1").still().still().spur, ["zufall", "beschwerde", "parkplatz"], "Zufall")
# Hinweis auf den Mitschnitt kommt einmal vor dem Hauptmenue
M.VORWEG = "mitschnitt"; p = P(); soll(p.still().spur, ["mitschnitt", "haupt"], "Mitschnitt-Hinweis"); M.VORWEG = None
# Dauerlauf: 3000 zufaellige Anrufer, keiner haengt fest, jeder wird spaetestens nach der Hoechstdauer verabschiedet
r = random.Random(1); laengste = gemessen = 0
for _ in range(3000):
    p = P(r.random); p.a.start(0); p.spur.clear()
    while not p.aus:
        if p.a.geplant and r.random() < .1 and p.a.naechstes() >= p.t: p.t = p.a.naechstes(); p.a.faellig(p.t)
        elif r.random() < .3: p.still()
        else: p.t = min(p.a.wann, p.t + r.choice([.2, .3, 2, 8, 15])); p.a.taste(r.choice("0123456789*#"), p.t)
        assert p.t < M.MAX_GESPRAECH + 120, p.spur[-5:]
    assert all(p.spur.count(s) <= 1 for s in M.STOERUNGEN); gemessen += "messung" in p.spur
    laengste = max(laengste, p.t)
print(f"OK: {n} Faelle richtig, 3000 Zufallsanrufe ohne Haenger, {gemessen} mit Messung (laengster {laengste/60:.0f} min)")
