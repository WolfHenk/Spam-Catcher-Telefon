#!/usr/bin/env python3
"""Spam-Catcher-Telefon - Start. Liest die Einstelldatei, startet baresip als IP-Telefon und haengt die Steuerung daran.
Mitschnitt: baresip schreibt beide Richtungen als WAV, nach dem Gespraech mischt sox daraus eine MP3-Datei."""
import asyncio, csv, datetime, glob, json, logging, os, pathlib, re, shutil, signal, subprocess, sys, time, urllib.parse, urllib.request, wave, zoneinfo
import menue as M
from steuerung import Betrieb
log = logging.getLogger("spam-catcher"); HIER = pathlib.Path(__file__).resolve().parent
DATEI = os.environ.get("SPAM_CATCHER_CONF", "/etc/spam-catcher-telefon/spam-catcher.conf")
VORGABE = {"FRITZBOX": "fritz.box", "BENUTZERNAME": "", "KENNWORT": "", "MAX_MINUTEN": "60", "STOERUNGEN_PROZENT": "50",
    "ZEITANSAGE_MUSEUM": "nein", "TELEFON_FLATRATE": "nein",
    "MITSCHNITT": "nein", "MITSCHNITT_HINWEIS": "ja", "MITSCHNITT_ORDNER": "/var/lib/spam-catcher-telefon/mitschnitte",
    "MESSPROTOKOLL": "nein", "MESSPROTOKOLL_ORDNER": "/var/lib/spam-catcher-telefon/messprotokolle",
    "DURCHWAHL": "nein", "DURCHWAHL_CODE": "", "DURCHWAHL_ZIEL": "", "WEBHOOK_BEGINN": "", "WEBHOOK_ENDE": "", "NACHRICHTEN": "nein", "NACHRICHTEN_ORDNER": "/var/lib/spam-catcher-telefon/nachrichten"}
def halt(text): log.error("NICHT GESTARTET: %s", text); sys.exit(78)      # 78: Einstellung falsch, systemd startet dann nicht neu
def einstellungen(pfad):
    e = dict(VORGABE)
    try: zeilen = pathlib.Path(pfad).read_text(encoding="utf-8").splitlines()
    except OSError as f: halt(f"{pfad} nicht lesbar ({f.strerror})")
    for nr, z in enumerate(zeilen, 1):
        z = z.strip()
        if not z or z.startswith("#"): continue
        k, gleich, w = z.partition("="); k = k.strip().upper()
        if not gleich or k not in e: halt(f"{pfad}, Zeile {nr}: unbekannte Einstellung")
        e[k] = w.strip()
    if not e["BENUTZERNAME"] or not e["KENNWORT"]: halt(f"Bitte BENUTZERNAME und KENNWORT des IP-Telefons in {pfad} eintragen, danach: sudo systemctl restart spam-catcher-telefon")
    if not re.fullmatch(r"[\w.:\[\]-]+", e["FRITZBOX"]): halt("FRITZBOX: nur Name oder Adresse, zum Beispiel fritz.box")
    if not re.fullmatch(r"[\w.+*-]+", e["BENUTZERNAME"], re.A): halt("BENUTZERNAME: bitte nur Buchstaben ohne Umlaute, Ziffern und . + * - _")
    if re.search(r'[\s;,<>"]', e["KENNWORT"]): halt('KENNWORT: bitte ohne Leerzeichen und ohne ; , < > "')
    for k in ("MITSCHNITT", "MITSCHNITT_HINWEIS", "MESSPROTOKOLL", "NACHRICHTEN", "DURCHWAHL", "ZEITANSAGE_MUSEUM", "TELEFON_FLATRATE"):
        if e[k].lower() not in ("ja", "nein"): halt(f"{k}: bitte ja oder nein")
        e[k] = e[k].lower() == "ja"
    for k, a, b in (("MAX_MINUTEN", 1, 600), ("STOERUNGEN_PROZENT", 0, 100)):
        if not e[k].isdigit() or not a <= int(e[k]) <= b: halt(f"{k}: bitte eine Zahl von {a} bis {b}")
        e[k] = int(e[k])
    if e["DURCHWAHL"] and not re.fullmatch(r"[0-9]{6,12}", e["DURCHWAHL_CODE"]): halt("DURCHWAHL_CODE: bitte 6 bis 12 Ziffern")
    if e["DURCHWAHL"] and not re.fullmatch(r"\*\*[0-9]{1,3}", e["DURCHWAHL_ZIEL"]): halt("DURCHWAHL_ZIEL: bitte die interne Nummer eines Telefons an der FRITZ!Box, zum Beispiel **610")
    for k in ("WEBHOOK_BEGINN", "WEBHOOK_ENDE"):
        if e[k] and not re.fullmatch(r"https?://[^\s/]+(/.*)?", e[k]): halt(f"{k}: bitte eine Adresse, die mit http:// oder https:// beginnt")
    if e["ZEITANSAGE_MUSEUM"] and not e["TELEFON_FLATRATE"]: halt("ZEITANSAGE_MUSEUM=ja ruft bei jedem Wiegenlied in Bochum an. Das geht nur mit Flatrate ins Festnetz, bitte mit TELEFON_FLATRATE=ja bestaetigen")
    return e

def ansagen(ziel):
    """Mitgelieferte Ansagen, ersetzt durch eigene WAV gleichen Namens aus dem Ordner "ansagen" neben der Einstelldatei.
    Laenge messen und Stille anhaengen macht das Programm. Ein Update des Pakets fasst die eigenen Dateien nicht an."""
    eigene = sorted(pathlib.Path(DATEI).parent.joinpath("ansagen").glob("*.wav"))
    if not eigene: return HIER / "ansagen"
    shutil.rmtree(ziel, ignore_errors=True); ziel.mkdir(mode=0o700); dauer = json.loads((HIER / "ansagen/dauer.json").read_text())
    for f in (HIER / "ansagen").glob("*.wav"): (ziel / f.name).symlink_to(f)
    for f in eigene:
        if f.stem not in M.STATIONEN: halt(f"{f}: eine Ansage dieses Namens gibt es nicht, die Namen stehen in BAUM.md")
        try:
            with wave.open(str(f)) as w: form, b = (w.getnchannels(), w.getsampwidth(), w.getframerate()), w.readframes(w.getnframes())
        except (OSError, EOFError, wave.Error) as x: halt(f"{f} nicht lesbar ({x})")
        if form != (1, 2, 8000): halt(f"{f}: bitte 8000 Hz, mono, 16 Bit")
        dauer[f.stem] = round(len(b) / 16000, 3); (ziel / f.name).unlink()
        with wave.open(str(ziel / f.name), "wb") as w: w.setparams((1, 2, 8000, 0, "NONE", "")); w.writeframes(b + bytes(16000 * (M.STATIONEN[f.stem].get("frist", M.FRIST) + 6)))
    (ziel / "dauer.json").write_text(json.dumps(dauer)); log.info("Eigene Ansagen: %s", ", ".join(f.stem for f in eigene)); return ziel

def dateiname(anrufer, beginn):
    return datetime.datetime.fromtimestamp(beginn, zoneinfo.ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d_%H-%M-%S") + "_" + (re.sub(r"[^0-9+*#]", "", re.sub(r"^sips?:|@.*", "", anrufer)) or "unbekannt")
def abliefern(warten, ziel, endung, was):
    """Fertige Dateien ans Ziel bringen. Ist es nicht erreichbar, warten sie bis nach dem naechsten Gespraech."""
    for f in sorted(warten.glob("*" + endung)):
        try: ziel.mkdir(parents=True, exist_ok=True); teil = ziel / (f.name + ".teil"); shutil.copyfile(f, teil); teil.rename(ziel / f.name); f.unlink(); log.info("%s gespeichert: %s", was, ziel / f.name)
        except OSError as x: return log.error("%s: %s nicht beschreibbar (%s). Datei wartet in %s und wird nach dem naechsten Gespraech erneut abgelegt", was, ziel, x.strerror, warten)

class Mitschnitt:
    """roh: Ordner fuer die laufende Aufnahme. warten: fertige MP3, solange das Ziel (etwa ein NAS) nicht erreichbar ist."""
    def __init__(self, stand, ziel): self.roh, self.warten, self.ziel, self.sperre = stand / "roh", stand / "wartend", pathlib.Path(ziel), asyncio.Lock(); [o.mkdir(parents=True, exist_ok=True) for o in (self.roh, self.warten)]; [f.unlink() for f in self.roh.glob("*")]
    async def fertig(self, anrufer, beginn):
        async with self.sperre:
            await asyncio.sleep(.5); wav = sorted(self.roh.glob("*.wav"))        # baresip schliesst die Dateien am Gespraechsende
            mp3 = self.warten / (dateiname(anrufer, beginn) + ".mp3")
            if wav:
                ein = [x for f in wav for x in ("-v", "0.8", str(f))]
                p = await asyncio.create_subprocess_exec("sox", *(["-m"] if len(wav) > 1 else []), *ein, "-c", "1", "-C", "32", str(mp3), stderr=asyncio.subprocess.PIPE); _, f = await p.communicate()
                if p.returncode: log.error("Mitschnitt: sox meldet %s", f.decode(errors="replace").strip()); mp3.unlink(missing_ok=True)
                [x.unlink() for x in wav]
            await asyncio.to_thread(abliefern, self.warten, self.ziel, ".mp3", "Mitschnitt")

def messprotokoll(warten, ziel, anrufer, beginn, zeilen):
    """Eine CSV je Gespraech: Stationen und Tasten mit Sekunde, kein Ton"""
    warten.mkdir(parents=True, exist_ok=True); neu = warten / (dateiname(anrufer, beginn) + ".csv")
    with open(neu, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(("Sekunde", "Ereignis", "Wert")); w.writerows((str(a).replace(".", ","), b, c) for a, b, c in zeilen)
    abliefern(warten, ziel, ".csv", "Messprotokoll")

def nachricht(warten, ziel, anrufer, art, teile):
    """Hinterlassene Nachricht als MP3 speichern. Teile (erster und zweiter Versuch) kommen hintereinander in eine Datei."""
    warten.mkdir(parents=True, exist_ok=True); name = f"{dateiname(anrufer, time.time())}_{art}"; roh, mp3 = warten / (name + ".roh"), warten / (name + ".mp3")
    with wave.open(str(roh), "wb") as w: w.setparams((1, 2, 8000, 0, "NONE", "")); w.writeframes(bytes(16000).join(teile))
    p = subprocess.run(["sox", "-t", "wav", str(roh), "-C", "32", str(mp3), "norm", "-3"], capture_output=True, text=True)
    if p.returncode: log.error("Nachricht: sox meldet %s, die Aufnahme bleibt als WAV", p.stderr.strip()); mp3.unlink(missing_ok=True); roh.rename(warten / (name + ".wav"))
    else: roh.unlink()
    for endung in (".mp3", ".wav"): abliefern(warten, ziel, endung, "Nachricht")

class Webhook:
    """Ruft bei Gespraechsbeginn und -ende je eine Adresse auf. Laeuft nebenher, das Gespraech wartet nie darauf.
    Es zaehlt immer nur der letzte Zustand; klappt ein Aufruf nicht, wird er wiederholt, bis er gelingt oder ein neuer Zustand kommt."""
    PAUSEN = (0, 2, 5, 15, 30, 60)
    def __init__(self, beginn, ende): self.url = {True: beginn, False: ende}; self.an = False; self.neu, self.fertig = asyncio.Event(), asyncio.Event(); self.neu.set()
    def setzen(self, an): self.an = an; self.fertig.clear(); self.neu.set()
    def rufen(self, url):
        """Leer = alles gut, sonst der Fehler. Die Adresse selbst kommt nie ins Protokoll, sie kann ein Kennwort enthalten."""
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.parse.quote(url, safe="%/:?=&+,;@()[]!$'*~#"), timeout=5) as r: r.read(4096); return ""
        except Exception as f: return f"HTTP {f.code}" if hasattr(f, "code") else type(getattr(f, "reason", f)).__name__
    async def laufen(self):
        while True:
            await self.neu.wait(); self.neu.clear(); an = self.an; was = "Beginn" if an else "Ende"
            for nr, pause in enumerate(self.PAUSEN if self.url[an] else (), 1):
                if pause:
                    try: await asyncio.wait_for(self.neu.wait(), pause); break       # neuer Zustand, der alte ist hinfaellig
                    except asyncio.TimeoutError: pass
                fehler = await asyncio.to_thread(self.rufen, self.url[an])
                if not fehler: log.info("Webhook %s: ausgefuehrt", was); break
                log.warning("Webhook %s: %s, Versuch %d von %d", was, fehler, nr, len(self.PAUSEN))
            if not self.neu.is_set(): self.fertig.set()

def telefon_einrichten(o, e, roh, ctrl, museum=None):
    """museum: None = ohne, False = Haupttelefon mit virtueller Soundkarte, True = zweites Telefon, das nur beim Museum anruft"""
    haupt = museum is not True
    """Ordner fuer baresip schreiben. Er liegt im Arbeitsspeicher (/run) und ist nur fuer den Dienst lesbar."""
    o.mkdir(mode=0o700, parents=True, exist_ok=True); o.chmod(0o700)
    module = next(iter(glob.glob("/usr/lib/baresip/modules") + glob.glob("/usr/lib/*/baresip/modules")), None) or halt("baresip-Module nicht gefunden, ist baresip-core installiert?")
    ohr = haupt and b"auplay_register" in pathlib.Path(module, "aufile.so").read_bytes()      # erst baresip ab 1.1 kann den Ton weiterreichen
    (o / "config").write_text(f"""# erzeugt von start.py, Aenderungen gehen verloren
poll_method epoll
call_local_timeout 120
call_max_calls 1
audio_player {f'aufile,{o}/ohr' if ohr else 'aubridge,ohr' if haupt else 'alsa,hw:SpamCatcher,0,2'}
audio_source {f'aufile,{HIER}/ansagen/stille.wav' if haupt else 'alsa,hw:SpamCatcher,1,3'}
audio_alert aubridge,nix
ausrc_format s16
auplay_format s16
auenc_format s16
audec_format s16
audio_buffer 20-160
jitter_buffer_type fixed
jitter_buffer_delay 5-10
rtp_stats no
module_path {module}
module g711.so
module aufile.so
module aubridge.so
{'module alsa.so' if museum is not None else '# ohne Soundkarte'}
{f'module sndfile.so{chr(10)}snd_path {roh}' if roh else '# kein Mitschnitt'}
module_tmp uuid.so
module_tmp account.so
{f'module_app ctrl_tcp.so{chr(10)}ctrl_tcp_listen 127.0.0.1:{ctrl}' if haupt else ''}
module_app menu.so
{os.environ.get('SPAM_CATCHER_EXTRA' if haupt else 'SPAM_CATCHER_EXTRA2', '')}
""")
    (o / "ohr").unlink(missing_ok=True)
    if ohr: os.mkfifo(o / "ohr", 0o600)      # Rohr statt Datei: der Ton wird nur auf Tasten abgehoert, nie gespeichert
    (o / "accounts").touch(mode=0o600); (o / "accounts").chmod(0o600)
    (o / "accounts").write_text(f"<sip:{e['BENUTZERNAME']}@{e['FRITZBOX']}>;auth_pass={e['KENNWORT']};answermode={'auto' if haupt else 'manual'};regint={300 if haupt else 0}\n"); (o / "contacts").write_text("")
    return o / "ohr" if ohr else None

async def main():
    e = einstellungen(DATEI); M.MAX_GESPRAECH = 60 * e["MAX_MINUTEN"]; M.STOERUNGEN = {n: (e["STOERUNGEN_PROZENT"] / 100, *z[1:]) for n, z in M.STOERUNGEN.items()}
    lauf = pathlib.Path(os.environ.get("RUNTIME_DIRECTORY", "/run/spam-catcher-telefon")); stand = pathlib.Path(os.environ.get("STATE_DIRECTORY", "/var/lib/spam-catcher-telefon"))
    ctrl = int(os.environ.get("SPAM_CATCHER_CTRL", 4444)); mit = Mitschnitt(stand, e["MITSCHNITT_ORDNER"]) if e["MITSCHNITT"] else None; jobs = set()
    if mit and e["MITSCHNITT_HINWEIS"]: M.VORWEG = "mitschnitt"
    log.info("Mitschnitt %s", f"an, Ziel {mit.ziel}, Hinweis {'an' if M.VORWEG else 'AUS'}" if mit else "aus")
    karte = os.path.exists("/proc/asound/SpamCatcher"); museum = lauf / "museum" if e["ZEITANSAGE_MUSEUM"] and karte else None
    if e["ZEITANSAGE_MUSEUM"] and not karte: log.warning("Virtuelle Soundkarte fehlt (Modul snd-aloop), die Zeit wird mit eigener Stimme angesagt")
    log.info("Zeitansage %s", f"vom Telefonmuseum Bochum, Nummer {M.ZEIT_NUMMER}, Flatrate bestaetigt" if museum else "mit eigener Stimme")
    if museum: telefon_einrichten(museum, e, None, ctrl, True)
    M.ZEIT_NUMMER = os.environ.get("SPAM_CATCHER_ZEIT", M.ZEIT_NUMMER)
    ohr = telefon_einrichten(lauf / "telefon", e, mit and mit.roh, ctrl, False if museum else None)
    if ohr: log.info("Tasten werden als Meldung und als Ton erkannt")
    else: log.warning("Tasten werden nur als Meldung der FRITZ!Box erkannt, fuer die Erkennung am Ton ist baresip ab 1.1 noetig (Debian 13)")
    log.info("Messprotokoll %s", f"an, Ziel {e['MESSPROTOKOLL_ORDNER']}" if e["MESSPROTOKOLL"] else "aus")
    an = e["NACHRICHTEN"] and ohr
    M.einschalten(an, e["DURCHWAHL"])
    if e["NACHRICHTEN"] and not an: log.warning("NACHRICHTEN geht erst mit baresip ab 1.1 (Debian 13), bleibt aus")
    log.info("Nachrichten hinterlassen: %s", f"an, Ziel {e['NACHRICHTEN_ORDNER']}" if an else "aus")
    # baresip 1.1 nennt beim Weitergeben den Vermittler nicht, die FRITZ!Box verlangt das aber (429); deshalb haengt die Kopfzeile hier mit dran
    durchwahl = (e["DURCHWAHL_CODE"], f"sip:{e['DURCHWAHL_ZIEL']}@{e['FRITZBOX']};user=phone\r\nReferred-By: <sip:{e['BENUTZERNAME']}@{e['FRITZBOX']}>") if e["DURCHWAHL"] else None
    if durchwahl and durchwahl[0] == "123458": log.warning("DURCHWAHL_CODE ist noch die mitgelieferte Beispielzahl, die kennt jeder. Bitte aendern")
    log.info("Geheime Durchwahl %s", f"eingerichtet, Ziel {e['DURCHWAHL_ZIEL']}" if durchwahl else "aus")
    hook = Webhook(e["WEBHOOK_BEGINN"], e["WEBHOOK_ENDE"]) if e["WEBHOOK_BEGINN"] or e["WEBHOOK_ENDE"] else None      # meldet beim Start einmal "Ende"
    log.info("Webhook %s", "eingerichtet" if hook else "aus")
    def sichern(*x): j = asyncio.ensure_future(asyncio.to_thread(nachricht, stand / "nachrichten-wartend", pathlib.Path(e["NACHRICHTEN_ORDNER"]), *x)); jobs.add(j); j.add_done_callback(jobs.discard)
    def danach(anrufer, beginn, zeilen):
        if hook: hook.setzen(False)
        x = [mit.fertig(anrufer, beginn)] if mit else []
        if e["MESSPROTOKOLL"]: x.append(asyncio.to_thread(messprotokoll, stand / "messprotokoll-wartend", pathlib.Path(e["MESSPROTOKOLL_ORDNER"]), anrufer, beginn, zeilen))
        for y in x: j = asyncio.ensure_future(y); jobs.add(j); j.add_done_callback(jobs.discard)
    b = Betrieb(ansagen(lauf / "ansagen"), lauf, ("127.0.0.1", ctrl), danach, museum, ohr, sichern if an else None, durchwahl, hook and (lambda: hook.setzen(True)))
    if hook: melder = asyncio.create_task(hook.laufen())
    with open(lauf / "telefon" / "protokoll", "w") as aus: tel = await asyncio.create_subprocess_exec("baresip", "-f", str(lauf / "telefon"), cwd=lauf, stdin=asyncio.subprocess.DEVNULL, stdout=aus, stderr=aus)
    schluss = asyncio.Event(); [asyncio.get_running_loop().add_signal_handler(s, schluss.set) for s in (signal.SIGTERM, signal.SIGINT)]
    laeuft = [asyncio.ensure_future(x) for x in (b.laufen(), tel.wait(), schluss.wait())]
    await asyncio.wait(laeuft, return_when=asyncio.FIRST_COMPLETED)
    if b.zeit: b.museum_aus(); await asyncio.sleep(.5)
    if tel.returncode is None:
        tel.send_signal(signal.SIGINT)                                         # meldet sich bei der FRITZ!Box ab
        try: await asyncio.wait_for(tel.wait(), 5)
        except asyncio.TimeoutError: tel.kill()
    if hook:                                                                   # nie eingeschaltet zuruecklassen
        hook.setzen(False)
        try: await asyncio.wait_for(hook.fertig.wait(), 12)
        except asyncio.TimeoutError: log.error("Webhook Ende: beim Beenden nicht gelungen")
        melder.cancel()
    if jobs: await asyncio.wait(jobs, timeout=60)
    if not schluss.is_set(): log.error("baresip oder Steuerung unerwartet beendet"); os._exit(1)
    [j.cancel() for j in laeuft]

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s" if os.environ.get("JOURNAL_STREAM") else "%(asctime)s %(message)s")
    asyncio.run(main())
