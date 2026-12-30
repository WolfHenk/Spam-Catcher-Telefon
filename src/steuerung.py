#!/usr/bin/env python3
"""Spam-Catcher-Telefon - Steuerung. Haengt an baresip (ctrl_tcp, nur lokal), wertet Tasten aus und spielt Ansagen.

Aufbau: Ablauf = reine Logik ohne Uhr und Telefon (dadurch testbar), Betrieb = Verbindung zu baresip.
Verriegelung: Eine Ansage laeuft nur bei bestehendem Gespraech; nach dem Gespraech ist alles zurueckgesetzt.
"""
import array, asyncio, collections, datetime, json, logging, math, os, pathlib, random, re, sys, time, wave, zoneinfo
import menue as M
from toene import Tonwahl
log = logging.getLogger("spam-catcher")
RATE = 8000

class Ablauf:
    """spielen(station) -> Dauer der Ansage in s. auflegen(). Aufrufer liefert Zeit (t) und ruft faellig() zu self.wann."""
    def __init__(self, spielen, auflegen, zufall=random.random, gehoert=lambda: True, code="", verbinden=lambda: None):
        """code: geheime Durchwahl, leer = keine; verbinden(): an das echte Telefon weitergeben. gehoert() -> hat der Anrufer waehrend der laufenden Aufnahme gesprochen?"""
        self.spielen, self.auflegen, self.zufall, self.gehoert = spielen, auflegen, zufall, gehoert; self.code, self.verbinden = code, verbinden
        self.wann = None; self.station = None
    def start(self, t):
        self.beginn, self.weg, self.letzte, self.tiefe = t, [], collections.deque(maxlen=M.HEKTIK_TASTEN), 0
        self.sperre, self.ruhe, self.tasten, self.ende, self.haltepunkt = 0, M.ZUFALL_PAUSE, 0, False, M.START
        self.vorige = ("", -1); self.puffer, self.echt, self.gewaehlt, self.versuche = "", False, False, 0
        # je Anruf einmal auslosen; was dran war, faellt aus der Liste und kommt erst im naechsten Anruf wieder
        self.geplant = sorted((t + v + self.zufall() * (b - v), n) for n, (anteil, v, b) in M.STOERUNGEN.items() if self.zufall() < anteil)
        self.zu(M.VORWEG or M.START, t)
    def zu(self, n, t):
        if n == M.HIER: n = self.haltepunkt
        if t - self.beginn >= M.MAX_GESPRAECH and not self.ende and not self.echt: self.ende = True; n = M.ENDE
        s = M.STATIONEN[n]
        if n == M.START: self.weg = []
        if n == "zeit_gut": self.tiefe = 0
        if "danach" not in s: self.haltepunkt = n
        if self.station in M.OHNE_STOERUNG and n not in M.OHNE_STOERUNG: self.geplant = sorted((max(x, t + M.STOERUNG_NACHRUHE), m) for x, m in self.geplant)
        self.station = n; self.puffer = ""; log.info("Station %s", n)
        d = self.spielen(n)
        self.wann = t + d + (0 if "danach" in s and "aufnehmen" not in s else s.get("frist", M.FRIST))
    def aufgenommen(self, t):
        """Aufnahme zu Ende: Raute, Stille oder Zeit abgelaufen"""
        s = M.STATIONEN[self.station]; self.zu(s["danach"] if self.gehoert() else s["leer"], t)
    def eingegeben(self, t):
        """Antwort auf die Familienfrage pruefen, hoechstens drei Versuche je Anruf"""
        s = M.STATIONEN[self.station]
        if self.code and self.puffer == self.code: self.echt, self.gewaehlt = True, False; self.geplant = []; return self.zu("durchstellen", t)
        self.versuche += 1; self.zu(s["falsch"] if self.versuche < 3 else s["falsch_ende"], t)
    def stoeren(self, t):
        """Zeitpunkt einer Stoerung erreicht: unterbrechen, oder verschieben, wenn es gerade nicht passt."""
        (_, n), *rest = self.geplant; s = M.STATIONEN[self.station]
        if self.ende or self.echt: self.geplant = []; return
        if self.station in M.OHNE_STOERUNG or "jede" in s or s.get("fest"): self.geplant = sorted([(t + 15, n), *rest]); return
        self.zu(n, t); self.geplant = [(max(x, self.wann + M.STOERUNG_ABSTAND + self.zufall() * M.STOERUNG_STREUUNG), m) for x, m in rest]
    def naechstes(self): return min([self.wann, *(x for x, _ in self.geplant[:1])])
    def faellig(self, t):
        if self.geplant and self.geplant[0][0] <= self.wann and self.geplant[0][0] <= t + .01: return self.stoeren(t)
        s = M.STATIONEN[self.station]
        if "eingabe" in s: return self.eingegeben(t)
        if "danach" not in s: return self.zu(s.get("schweigen", M.STILLE), t)
        if "aufnehmen" in s: return self.aufgenommen(t)
        if s["danach"] is None: self.wann = None; return self.auflegen()
        if self.station == "durchstellen" and not self.gewaehlt: self.gewaehlt = True; self.wann = t + 60; return self.verbinden()      # hoechstens 60 s klingeln
        if self.station == "durchstellen_fehler": self.echt = False
        self.zu(s["danach"], t)
    def taste(self, k, t):
        if self.wann is None or k not in "0123456789*#": return
        doppelt = k == self.vorige[0] and t - self.vorige[1] < .15; self.vorige = (k, t)
        if doppelt: return                   # die FRITZ!Box meldet manchen Tastendruck zweimal (gemessen: 55 ms Abstand)
        self.tasten += 1; s = M.STATIONEN[self.station]
        if self.echt: return
        if self.ende or s.get("danach", 0) is None: return
        if t < self.sperre: self.sperre = t + 1.2; return   # Rest des Gehaemmers verschlucken
        if "aufnehmen" in s: return self.aufgenommen(t) if k == "#" else None
        if s.get("fest"): return             # Messung laeuft unbeirrt weiter
        if "eingabe" in s:                   # Stern = von vorn, Raute = fertig, sonst Pruefung nach der letzten Ziffer
            self.puffer = "" if k == "*" else self.puffer + k.strip("#"); self.wann = max(self.wann, t + 12)
            return self.eingegeben(t) if k == "#" or len(self.puffer) >= len(self.code) else None
        if s.get("ernst"): return self.zu(s["tasten"][k], t) if k in s["tasten"] else None
        if "jede" in s:                      # Wiegenlied und Zeitansage: jede Taste wirkt sofort
            self.letzte.clear(); return self.zu(s["jede"], t)
        self.letzte.append(t)
        if len(self.letzte) == M.HEKTIK_TASTEN and t - self.letzte[0] <= M.HEKTIK_ZEIT:
            n = M.HEKTIK[min(self.tiefe, len(M.HEKTIK) - 1)]; self.tiefe += 1
            self.letzte.clear(); self.sperre = t + 1.2; return self.zu(n, t)
        if "danach" in s: return             # reine Ansage laeuft zu Ende
        if k in s["tasten"]:
            self.ruhe -= 1
            if self.station not in M.OHNE_ZUFALL and self.ruhe < 0 and self.zufall() < M.ZUFALL_ANTEIL:
                self.ruhe = M.ZUFALL_PAUSE; return self.zu(M.ZUFALL, t)
            self.weg.append(self.station); return self.zu(s["tasten"][k], t)
        if k == "0": return self.zu(M.START, t)
        if k == "*": return self.zu(self.weg.pop() if self.weg else M.START, t)
        self.zu(M.UNBELEGT, t)

def lies(pfad):
    with wave.open(str(pfad)) as w: return array.array("h", w.readframes(w.getnframes()))

def zeitansage(ordner, station, jetzt):
    """Text + 'Beim naechsten Ton ist es ...'; der Ton liegt genau auf der angesagten Sekunde."""
    text = M.STATIONEN[station]["text"]
    d = lies(ordner / f"{station}.wav")[: int(json.loads((ordner / "dauer.json").read_text())[station] * RATE)] if text else array.array("h")
    ziel = jetzt + datetime.timedelta(seconds=len(d) / RATE + 7); ziel += datetime.timedelta(seconds=-ziel.timestamp() % 10); ziel = ziel.replace(microsecond=0) if ziel.microsecond < 500000 else ziel.replace(microsecond=0) + datetime.timedelta(seconds=1)
    for b in ("z_start", f"z_h{ziel.hour}", f"z_m{ziel.minute}", f"z_s{ziel.second}"): d += lies(ordner / f"{b}.wav") + array.array("h", bytes(2 * 800))
    fehlt = int((ziel - jetzt).total_seconds() * RATE) - len(d)
    d += array.array("h", bytes(2 * max(0, fehlt))) + lies(ordner / "z_ton.wav")
    return d, ziel

class Betrieb:
    def __init__(self, ordner, lauf, adresse=("127.0.0.1", 4444), danach=None, museum=None, ohr=None, nachricht=None, durchwahl=None, davor=None):
        """danach(anrufer, beginn, protokoll): wird nach jedem Gespraech aufgerufen. museum: Ordner des zweiten Telefons fuer die echte Zeitansage.
        ohr: Rohr (FIFO), in das baresip den Ton des Anrufers schreibt; daraus werden nur die Tastentoene gelesen."""
        self.ohr = ohr; self.tonwahl = Tonwahl(); self.vorher, self.offen = {}, []
        self.davor = davor                                                     # davor(): Gespraech beginnt
        self.nachricht = nachricht; self.band = None; self.teile, self.letzte_aufnahme = [], b""      # nachricht(anrufer, art, teile): Nachricht speichern
        self.museum = museum; self.zeit = self.umschalten = None; self.live = self.aufschaltung = False
        self.ordner, self.lauf, self.adresse, self.danach = pathlib.Path(ordner), pathlib.Path(lauf), adresse, danach
        self.dauer = json.loads((self.ordner / "dauer.json").read_text()); self.wecker = None; self.nr = 0; self.aktiv = None; self.angemeldet = None
        fehlt = [n for n in M.STATIONEN if not (self.ordner / f"{n}.wav").exists()]
        if fehlt or M.pruefen(): sys.exit(f"ABBRUCH: Ansagen fehlen {fehlt} oder Menue fehlerhaft {M.pruefen()}")
        self.ablauf = Ablauf(self.spielen, lambda: self.senden("hangup"), gehoert=lambda: self.laut >= 25, code=durchwahl[0] if durchwahl else "", verbinden=lambda: self.senden("transfer", durchwahl[1]))
    def senden(self, befehl, params=""):
        b = json.dumps({"command": befehl, "params": params, "token": befehl}).encode()
        self.w.write(str(len(b)).encode() + b":" + b + b",")
    # --- Echte Zeitansage: ein zweites baresip ruft ab dem Wiegenlied beim Museum an, der Ton kommt ueber die virtuelle Soundkarte
    async def museum_anrufen(self):
        p = None
        try:
            p = await asyncio.create_subprocess_exec("stdbuf", "-o0", "baresip", "-f", str(self.museum), "-e", "/dial " + M.ZEIT_NUMMER, stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT); rest = b""
            async with asyncio.timeout(600):                                   # hoechstens 10 Minuten je Anruf
                while b := await p.stdout.read(4096):
                    rest = (rest + b)[-8192:]
                    if not self.live and b"Call established" in rest: self.live = True; log.info("Zeitansage des Museums ist dran")
                    if b" terminated (duration" in rest or b"session closed" in rest: break
        except (TimeoutError, OSError) as f: log.warning("Zeitansage des Museums: %r", f)
        finally:
            self.live = False
            if p and p.returncode is None:
                p.send_signal(2)
                try: await asyncio.wait_for(p.wait(), 4)
                except TimeoutError: p.kill()
            log.info("Zeitansage des Museums getrennt")
    def museum_aus(self):
        if self.umschalten: self.umschalten.cancel()
        self.umschalten = None; self.aufschaltung = False
        if self.zeit and not self.zeit.done(): self.zeit.cancel()
        self.zeit = None
    def museum_auf(self): self.umschalten = None; self.aufschaltung = True; self.senden("ausrc", "alsa,hw:SpamCatcher,1,2")
    def taste(self, weg, k, t):
        """Tasten kommen als Meldung der FRITZ!Box und als Ton. Kommt derselbe Druck auf beiden Wegen, zaehlt er einmal."""
        v = self.vorher.get(weg)
        if v and v[0] == k and t - v[1] < .15: return                          # die FRITZ!Box meldet manche Taste doppelt
        self.vorher[weg] = (k, t); self.offen = [o for o in self.offen if t - o[2] < .8]
        for o in self.offen:
            if o[0] != weg and o[1] == k: self.offen.remove(o); return
        self.offen.append((weg, k, t)); self.messen(f"Taste ({weg})", "x" if "eingabe" in M.STATIONEN[self.ablauf.station] else k);      # Antwort auf die Familienfrage nie festhalten
        self.ablauf.taste(k, t)
    def messen(self, was, wert): self.protokoll.append((round(time.time() - self.uhr, 2), was, wert))
    def horchen(self):
        """Ton des Anrufers aus dem Rohr holen, Tasten auswerten, Rest sofort verwerfen"""
        try: b = os.read(self.rohr, 65536)
        except BlockingIOError: return
        if self.band is not None: self.aufzeichnen(b)
        for k in self.tonwahl.hoeren(b):
            if self.aktiv: self.taste("ton", k, asyncio.get_running_loop().time()); self.stellen()
    # --- Nachricht hinterlassen: NUR waehrend einer Station mit "aufnehmen" wird der Ton des Anrufers behalten
    def band_an(self, art): self.band, self.art, self.laut = bytearray(), art, 0; self.ab = self.zuletzt = asyncio.get_running_loop().time() + .3
    def aufzeichnen(self, b):
        t = asyncio.get_running_loop().time()
        if t < self.ab: return                                                 # Rest des Signaltons
        self.band += b; x = array.array("h", b[:len(b) & ~1])
        for i in range(0, len(x) - 159, 160):
            if sum(v * v for v in x[i:i + 160]) > 160 * 300 ** 2: self.laut += 1; self.zuletzt = t
        if t - self.zuletzt > 10: self.ablauf.aufgenommen(t); self.stellen()
    def band_aus(self):
        if self.band is None: return
        ende = len(self.band) - max(0, int((asyncio.get_running_loop().time() - self.zuletzt - 1) * 8000)) * 2      # Stille am Schluss abschneiden
        if self.laut >= 25: self.letzte_aufnahme = bytes(self.band[:ende & ~1]); self.teile.append(self.letzte_aufnahme)
        self.band = None
    def ablegen(self):
        if self.teile and self.nachricht: self.nachricht(self.anrufer, self.art, self.teile)
        self.teile = []
    def leiern(self):
        """Letzte Aufnahme fuer die Kontrolle: hoechstens 12 s, erst zu schnell, dann langsamer werdend, mit leierndem Band"""
        x = array.array("h", self.letzte_aufnahme[:16000 * 18]); y = array.array("h"); p = 0.0; n = 0
        while p < len(x) - 1 and n < 8000 * 12:
            i = int(p); y.append(int(x[i] + (x[i + 1] - x[i]) * (p - i))); s = n / 8000; n += 1
            p += max(.55, 1.75 - .11 * s) * (1 + .09 * math.sin(2 * math.pi * 1.1 * s) + .03 * math.sin(2 * math.pi * 6.3 * s))
        g = max(map(abs, y), default=1) or 1; y = array.array("h", (int(v * 18000 / g) for v in y)); f = self.lauf / "wiedergabe.wav"
        with wave.open(str(f), "wb") as w: w.setparams((1, 2, RATE, 0, "NONE", "")); w.writeframes(y.tobytes() + bytes(16000 * 8))
        self.senden("ausrc", f"aufile,{f}"); return len(y) / RATE + .4
    def spielen(self, n):
        if n == "durchstellen": log.warning("GEHEIME DURCHWAHL RICHTIG EINGEGEBEN von %s", self.anrufer)
        self.band_aus(); s = M.STATIONEN[n]
        if s.get("ablegen"): self.ablegen()
        if s.get("aufnehmen"): self.band_an(s["aufnehmen"])
        if s.get("abspielen"): self.messen("Station", n); return self.leiern()
        self.messen("Station", n)
        zeit = M.STATIONEN[n].get("zeit")
        if n == "wiegenlied" and self.museum and self.zeit is None: self.zeit = asyncio.create_task(self.museum_anrufen())
        elif not zeit and n != "wiegenlied": self.museum_aus()
        if zeit and self.live:
            d = 0
            if n == "zeitfrage": d = self.dauer[n]; self.senden("ausrc", f"aufile,{self.ordner}/{n}.wav")
            if self.umschalten: self.umschalten.cancel(); self.umschalten = None
            if d: self.umschalten = asyncio.get_running_loop().call_later(d, self.museum_auf)
            elif not self.aufschaltung: self.museum_auf()
            jetzt = time.time(); ende = jetzt + d + M.STATIONEN[n]["frist"]; ende += -ende % 10 + 1.2      # erst nach dem Zeitton enden
            log.info("Zeitansage vom Museum"); return ende - jetzt - M.STATIONEN[n]["frist"]
        self.aufschaltung = False
        if not zeit: self.senden("ausrc", f"aufile,{self.ordner}/{n}.wav"); return self.dauer[n]
        d, ziel = zeitansage(self.ordner, n, datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Berlin")))
        self.nr = (self.nr + 1) % 4; p = self.lauf / f"zeit{self.nr}.wav"
        with wave.open(str(p), "wb") as w: w.setparams((1, 2, RATE, 0, "NONE", "")); w.writeframes(d.tobytes() + bytes(2 * RATE * 26))
        log.info("Zeitansage %s", ziel.strftime("%H:%M:%S")); self.senden("ausrc", f"aufile,{p}"); return len(d) / RATE
    def stellen(self):
        if self.wecker: self.wecker.cancel()
        self.wecker = None
        if self.aktiv and self.ablauf.wann is not None: self.wecker = asyncio.get_running_loop().call_at(self.ablauf.naechstes(), self.faellig)
    def faellig(self): self.ablauf.faellig(asyncio.get_running_loop().time()); self.stellen()
    def anmeldung(self, typ, grund):
        neu = typ == "REGISTER_OK"
        if neu != self.angemeldet:
            if neu: log.info("ANGEMELDET an der FRITZ!Box, das Telefon ist bereit")
            else: log.warning("ANMELDUNG FEHLGESCHLAGEN (%s). Bitte Adresse, Benutzername und Kennwort pruefen", grund or "keine Antwort")
        self.angemeldet = neu
    def ereignis(self, e):
        t, typ, ruf = asyncio.get_running_loop().time(), e.get("type"), e.get("id")
        if typ in ("REGISTER_OK", "REGISTER_FAIL"): return self.anmeldung(typ, e.get("param"))
        if typ == "CALL_ESTABLISHED" and not self.aktiv: self.beginnen(ruf, t, e.get("peeruri", "unbekannt"))
        elif ruf != self.aktiv: return
        elif typ == "CALL_DTMF_START" and e.get("param"): self.taste("meldung", e["param"], t)
        elif typ == "CALL_TRANSFER_FAILED" and self.ablauf.station == "durchstellen" and self.ablauf.gewaehlt: log.warning("Durchstellung nicht gelungen: %s", e.get("param")); self.ablauf.faellig(t)
        elif typ == "CALL_CLOSED":
            log.info("Gespraech beendet: %d s, %d Tasten, zuletzt %s", t - self.t0, self.ablauf.tasten, self.ablauf.station)
            self.band_aus(); self.ablegen(); self.letzte_aufnahme = b""; (self.lauf / "wiedergabe.wav").unlink(missing_ok=True)
            self.messen("Ende", self.ablauf.station); self.museum_aus(); self.aktiv = None; self.ablauf.wann = None; self.senden("ausrc", f"aufile,{self.ordner}/stille.wav")
            if self.danach: self.danach(self.anrufer, self.uhr, self.protokoll)
        else: return
        self.stellen()
    def abgleich(self, text):
        """Nach (Neu-)Verbindung: Gespraech verpasst -> Menue starten, Gespraech weg -> aufraeumen."""
        z = re.search(r"id (\w+)\].*?ESTABLISHED\s+(\S+)", text); t = asyncio.get_running_loop().time(); ruf = z and z[1]
        if ruf == self.aktiv: return
        if self.aktiv: self.ereignis({"type": "CALL_CLOSED", "id": self.aktiv})
        if ruf: log.warning("laufendes Gespraech uebernommen"); self.beginnen(ruf, t, z[2]); self.stellen()
    def beginnen(self, ruf, t, anrufer):
        self.aktiv, self.t0, self.uhr, self.anrufer = ruf, t, time.time(), anrufer; self.vorher, self.offen, self.tonwahl, self.protokoll = {}, [], Tonwahl(), []; self.band, self.teile, self.letzte_aufnahme, self.laut = None, [], b"", 0; log.info("Gespraech beginnt: %s", anrufer); self.ablauf.start(t)
        if self.davor: self.davor()
    async def laufen(self):
        if self.ohr: self.rohr = os.open(self.ohr, os.O_RDWR | os.O_NONBLOCK); asyncio.get_running_loop().add_reader(self.rohr, self.horchen)      # RDWR: kein Warten auf die Gegenseite
        while True:
            try: r, self.w = await asyncio.open_connection(*self.adresse)
            except OSError: await asyncio.sleep(1); continue
            log.info("mit baresip verbunden"); self.senden("listcalls"); self.senden("reginfo")   # laeuft schon ein Gespraech, schon angemeldet?
            try:
                while True:
                    n = int((await r.readuntil(b":"))[:-1]); e = json.loads(await r.readexactly(n)); await r.readexactly(1)
                    if e.get("event"): self.ereignis(e)
                    elif e.get("token") == "listcalls": self.abgleich(e.get("data", ""))
                    elif e.get("token") == "reginfo":
                        if re.search(r"\bOK\b", re.sub(r"\x1b\[[0-9;]*m", " ", e.get("data", ""))): self.anmeldung("REGISTER_OK", "")
                    elif e.get("ok") is False: log.warning("baresip lehnt ab: %s", e)
            except (asyncio.IncompleteReadError, ConnectionError): log.warning("Verbindung zu baresip verloren")
            self.w.close(); await asyncio.sleep(.1)
