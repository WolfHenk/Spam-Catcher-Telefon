#!/usr/bin/env python3
"""Spam-Catcher-Telefon - Steuerung. Haengt an baresip (ctrl_tcp, nur lokal), wertet Tasten aus und spielt Ansagen.

Aufbau: Ablauf = reine Logik ohne Uhr und Telefon (dadurch testbar), Betrieb = Verbindung zu baresip.
Verriegelung: Eine Ansage laeuft nur bei bestehendem Gespraech; nach dem Gespraech ist alles zurueckgesetzt.
"""
import array, asyncio, collections, datetime, json, logging, os, pathlib, random, re, sys, time, wave, zoneinfo
import menue as M
from toene import Tonwahl
log = logging.getLogger("spam-catcher")
RATE = 8000

class Ablauf:
    """spielen(station) -> Dauer der Ansage in s. auflegen(). Aufrufer liefert Zeit (t) und ruft faellig() zu self.wann."""
    def __init__(self, spielen, auflegen, zufall=random.random):
        self.spielen, self.auflegen, self.zufall = spielen, auflegen, zufall
        self.wann = None; self.station = None
    def start(self, t):
        self.beginn, self.weg, self.letzte, self.tiefe = t, [], collections.deque(maxlen=M.HEKTIK_TASTEN), 0
        self.sperre, self.ruhe, self.tasten, self.ende, self.haltepunkt = 0, M.ZUFALL_PAUSE, 0, False, M.START
        self.vorige = ("", -1)
        # je Anruf einmal auslosen; was dran war, faellt aus der Liste und kommt erst im naechsten Anruf wieder
        self.geplant = sorted((t + v + self.zufall() * (b - v), n) for n, (anteil, v, b) in M.STOERUNGEN.items() if self.zufall() < anteil)
        self.zu(M.VORWEG or M.START, t)
    def zu(self, n, t):
        if n == M.HIER: n = self.haltepunkt
        if t - self.beginn >= M.MAX_GESPRAECH and not self.ende: self.ende = True; n = M.ENDE
        s = M.STATIONEN[n]
        if n == M.START: self.weg = []
        if n == "zeit_gut": self.tiefe = 0
        if "danach" not in s: self.haltepunkt = n
        if self.station in M.OHNE_STOERUNG and n not in M.OHNE_STOERUNG: self.geplant = sorted((max(x, t + M.STOERUNG_NACHRUHE), m) for x, m in self.geplant)
        self.station = n; log.info("Station %s", n)
        d = self.spielen(n)
        self.wann = t + d + (0 if "danach" in s else s.get("frist", M.FRIST))
    def stoeren(self, t):
        """Zeitpunkt einer Stoerung erreicht: unterbrechen, oder verschieben, wenn es gerade nicht passt."""
        (_, n), *rest = self.geplant; s = M.STATIONEN[self.station]
        if self.ende: self.geplant = []; return
        if self.station in M.OHNE_STOERUNG or "jede" in s or s.get("fest"): self.geplant = sorted([(t + 15, n), *rest]); return
        self.zu(n, t); self.geplant = [(max(x, self.wann + M.STOERUNG_ABSTAND + self.zufall() * M.STOERUNG_STREUUNG), m) for x, m in rest]
    def naechstes(self): return min([self.wann, *(x for x, _ in self.geplant[:1])])
    def faellig(self, t):
        if self.geplant and self.geplant[0][0] <= self.wann and self.geplant[0][0] <= t + .01: return self.stoeren(t)
        s = M.STATIONEN[self.station]
        if "danach" not in s: return self.zu(s.get("schweigen", M.STILLE), t)
        if s["danach"] is None: self.wann = None; return self.auflegen()
        self.zu(s["danach"], t)
    def taste(self, k, t):
        if self.wann is None or k not in "0123456789*#": return
        doppelt = k == self.vorige[0] and t - self.vorige[1] < .15; self.vorige = (k, t)
        if doppelt: return                   # die FRITZ!Box meldet manchen Tastendruck zweimal (gemessen: 55 ms Abstand)
        self.tasten += 1; s = M.STATIONEN[self.station]
        if self.ende or s.get("danach", 0) is None: return
        if t < self.sperre: self.sperre = t + 1.2; return   # Rest des Gehaemmers verschlucken
        if s.get("fest"): return             # Messung laeuft unbeirrt weiter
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
    def __init__(self, ordner, lauf, adresse=("127.0.0.1", 4444), danach=None, museum=None, ohr=None):
        """danach(anrufer, beginn, protokoll): wird nach jedem Gespraech aufgerufen. museum: Ordner des zweiten Telefons fuer die echte Zeitansage.
        ohr: Rohr (FIFO), in das baresip den Ton des Anrufers schreibt; daraus werden nur die Tastentoene gelesen."""
        self.ohr = ohr; self.tonwahl = Tonwahl(); self.vorher, self.offen = {}, []
        self.museum = museum; self.zeit = self.umschalten = None; self.live = self.aufschaltung = False
        self.ordner, self.lauf, self.adresse, self.danach = pathlib.Path(ordner), pathlib.Path(lauf), adresse, danach
        self.dauer = json.loads((self.ordner / "dauer.json").read_text()); self.wecker = None; self.nr = 0; self.aktiv = None; self.angemeldet = None
        fehlt = [n for n in M.STATIONEN if not (self.ordner / f"{n}.wav").exists()]
        if fehlt or M.pruefen(): sys.exit(f"ABBRUCH: Ansagen fehlen {fehlt} oder Menue fehlerhaft {M.pruefen()}")
        self.ablauf = Ablauf(self.spielen, lambda: self.senden("hangup"))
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
        self.offen.append((weg, k, t)); self.messen(f"Taste ({weg})", k); self.ablauf.taste(k, t)
    def messen(self, was, wert): self.protokoll.append((round(time.time() - self.uhr, 2), was, wert))
    def horchen(self):
        """Ton des Anrufers aus dem Rohr holen, Tasten auswerten, Rest sofort verwerfen"""
        try: b = os.read(self.rohr, 65536)
        except BlockingIOError: return
        for k in self.tonwahl.hoeren(b):
            if self.aktiv: self.taste("ton", k, asyncio.get_running_loop().time()); self.stellen()
    def spielen(self, n):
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
        elif typ == "CALL_CLOSED":
            log.info("Gespraech beendet: %d s, %d Tasten, zuletzt %s", t - self.t0, self.ablauf.tasten, self.ablauf.station)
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
        self.aktiv, self.t0, self.uhr, self.anrufer = ruf, t, time.time(), anrufer; self.vorher, self.offen, self.tonwahl, self.protokoll = {}, [], Tonwahl(), []; log.info("Gespraech beginnt: %s", anrufer); self.ablauf.start(t)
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
