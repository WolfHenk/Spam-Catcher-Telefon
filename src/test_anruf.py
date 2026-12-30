#!/usr/bin/env python3
"""Ganzer Durchlauf ohne echte FRITZ!Box: nachgebaute Anmeldung mit Kennwortpruefung, zwei echte Anrufe, Mitschnitt als MP3.
Aufruf: test_anruf.py [ORDNER mit start.py]   (eigene Ports, stoert einen laufenden Dienst nicht; braucht baresip-core und sox)"""
import array, hashlib, json, math, os, pathlib, re, signal, socket, subprocess, sys, tempfile, threading, time, wave
prog = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent).resolve(); d = pathlib.Path(tempfile.mkdtemp(prefix="sct-")); gemeldet = []
def box():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("127.0.0.1", 15099)); h = lambda x: hashlib.md5(x.encode()).hexdigest()
    while True:
        b, von = s.recvfrom(8192); t = b.decode(errors="replace")
        if not t.startswith("REGISTER"): continue
        kopf = "".join(z + "\r\n" for z in t.split("\r\n") if re.match(r"(Via|From|Call-ID|CSeq|Contact):", z, re.I)) + re.search(r"(?m)^To:.*$", t)[0].strip() + ";tag=box\r\n"
        a = dict(re.findall(r'(\w+)="?([^",\r\n]+)"?', (re.search(r"Authorization:(.*)", t) or ["", ""])[1]))
        gut = a and a["response"] == (lambda x, y: h(f"{x}:{a['nonce']}:{a['nc']}:{a['cnonce']}:{a['qop']}:{y}") if "qop" in a else h(f"{x}:{a['nonce']}:{y}"))(h(f"{a['username']}:box:geheim%7!"), h(f"REGISTER:{a['uri']}"))
        gemeldet.append(bool(gut)); s.sendto(("SIP/2.0 " + ("200 OK\r\n" if gut else '401 Unauthorized\r\nWWW-Authenticate: Digest realm="box",nonce="abc",algorithm=MD5\r\n') + kopf + "Expires: 300\r\nContent-Length: 0\r\n\r\n").encode(), von)
threading.Thread(target=box, daemon=True).start()
def befehl(c, p="", ctrl=14445):
    b = json.dumps({"command": c, "params": p}).encode()
    with socket.create_connection(("127.0.0.1", ctrl), 3) as s: s.sendall(b"%d:%s," % (len(b), b)); time.sleep(.15)
MUSEUM = os.path.exists("/proc/asound/SpamCatcher")      # nur mit virtueller Soundkarte: modprobe snd-aloop id=SpamCatcher pcm_substreams=4 index=-2
ziel = d / "nas" / "mitschnitte"; (d / "nas").mkdir(mode=0o500); (d / "conf").write_text(f"# Test\nFRITZBOX=127.0.0.1:15099\nBENUTZERNAME=spam.falle\nKENNWORT=geheim%7!\nMITSCHNITT=Ja\nMESSPROTOKOLL=ja\nMESSPROTOKOLL_ORDNER={ziel}\nMITSCHNITT_ORDNER={ziel}\n" + ("ZEITANSAGE_MUSEUM=ja\nTELEFON_FLATRATE=ja\n" if MUSEUM else ""))
umg = {**os.environ, "SPAM_CATCHER_CONF": str(d / "conf"), "RUNTIME_DIRECTORY": str(d / "run"), "STATE_DIRECTORY": str(d / "stand"), "SPAM_CATCHER_CTRL": "14444", "SPAM_CATCHER_ZEIT": "sip:zeit@127.0.0.1:15080", "SPAM_CATCHER_EXTRA2": "sip_listen 127.0.0.1:15090\ndns_server 127.0.0.1:53\nnet_af ipv4", "SPAM_CATCHER_EXTRA": "sip_listen 127.0.0.1:15060\ndns_server 127.0.0.1:53\nnet_af ipv4"}
(d / "run").mkdir(); (d / "stand").mkdir(); P = []; log = open(d / "log", "w+")
try:
    P.append(subprocess.Popen([sys.executable, "-u", "-B", str(prog / "start.py")], env=umg, stdout=log, stderr=log)); time.sleep(4)
    o = d / "anrufer"; o.mkdir(); c = (d / "run/telefon/config").read_text(); c = re.sub(r"(?m)^(module sndfile|snd_path|audio_source|audio_player|ctrl_tcp_listen|sip_listen).*\n", "", c)
    with wave.open(str(d / "ton.wav"), "wb") as w:
        w.setparams((1, 2, 8000, 0, "NONE", ""))
        x = [int(6000 * math.sin(2 * math.pi * 2000 * i / 8000)) for i in range(8000 * 120)]
        for s, a, b in ((16.15, 697, 1209), (19.3, 697, 1336)):                             # Tasten 1 und 2 als Ton
            x[int(s * 8000):int(s * 8000) + 1600] = [int(5000 * (math.sin(2 * math.pi * a * i / 8000) + math.sin(2 * math.pi * b * i / 8000))) if i < 880 else 0 for i in range(1600)]
        w.writeframes(array.array("h", x).tobytes())
    (o / "config").write_text(c + f"audio_player aubridge,nix\naudio_source aufile,{d}/ton.wav\nctrl_tcp_listen 127.0.0.1:14445\nsip_listen 127.0.0.1:15070\n"); (o / "accounts").write_text("<sip:0301234567@127.0.0.1:15070>;regint=0\n"); (o / "contacts").write_text("")
    P.append(subprocess.Popen(["baresip", "-f", str(o)], cwd=o, stdin=subprocess.DEVNULL, stdout=open(o / "log", "w"), stderr=subprocess.STDOUT)); time.sleep(2)
    if MUSEUM:                                                                            # nachgebautes Museum: hebt ab und spielt 1300 Hz
        z = d / "zeit"; z.mkdir()
        with wave.open(str(d / "museum.wav"), "wb") as w: w.setparams((1, 2, 8000, 0, "NONE", "")); w.writeframes(array.array("h", (int(9000 * math.sin(2 * math.pi * 1300 * i / 8000)) for i in range(8000 * 120))).tobytes())
        (z / "config").write_text(c + f"audio_player aubridge,nix\naudio_source aufile,{d}/museum.wav\nctrl_tcp_listen 127.0.0.1:14446\nsip_listen 127.0.0.1:15080\n"); (z / "accounts").write_text("<sip:zeit@127.0.0.1:15080>;regint=0;answermode=auto\n"); (z / "contacts").write_text("")
        P.append(subprocess.Popen(["baresip", "-f", str(z)], cwd=z, stdin=subprocess.DEVNULL, stdout=open(z / "log", "w"), stderr=subprocess.STDOUT)); time.sleep(2)
    for nr in (1, 2):
        befehl("dial", "sip:spam.falle@127.0.0.1:15060"); time.sleep(16)                  # Hinweis abwarten, dann Hauptmenue
        for k in "12":                                                                    # 1. Anruf: Meldung und Ton zugleich, 2. Anruf: nur Ton
            if nr == 1: befehl("sndcode", k)
            time.sleep(3 if nr == 1 else 3.15)
        if MUSEUM and nr == 2:                                                             # haemmern bis zum Wiegenlied, dann Taste: Zeitansage
            for _ in range(4): [befehl("sndcode", "9") for _ in range(6)]; time.sleep(5)
            for _ in range(2): befehl("sndcode", "5"); time.sleep(6)
        befehl("hangup"); time.sleep(6); print(f"nach Anruf {nr}: am Ziel {len(list(ziel.glob('*.mp3'))) if nr > 1 else 0}, wartend {len(list((d / 'stand/wartend').glob('*.mp3')))}")
        (d / "nas").chmod(0o700)                                                          # ab jetzt ist das "NAS" erreichbar
finally:
    for p in reversed(P): p.send_signal(signal.SIGTERM)
    ende = [p.wait(12) for p in P]
gespeichert = [str(p) for p in (d / "run").rglob("*") if p.name == "ohr" and not p.is_fifo()]
log.seek(0); t = log.read(); print(t); st = re.findall(r"Station (\w+)", t); mp3 = sorted(ziel.glob("*.mp3")); f = []
if [x for x in st if x != "warte_taste"][:8] != ["mitschnitt", "haupt", "herr", "technik"] * 2: f.append(f"Stationen {st}")
if gemeldet[:2] != [False, True] or "ANGEMELDET" not in t: f.append(f"Anmeldung {gemeldet}")
if len(mp3) != 2: f.append(f"{len(mp3)} MP3")
for m in mp3:
    subprocess.run(["sox", str(m), "-r", "8000", "-b", "16", "-c", "1", str(d / "m.wav")], check=True)
    with wave.open(str(d / "m.wav")) as w: x = array.array("h", w.readframes(w.getnframes()))
    g = lambda hz, y: abs(sum(v * complex(math.cos(2 * math.pi * hz * i / 8000), math.sin(2 * math.pi * hz * i / 8000)) for i, v in enumerate(y))) / len(y) * 2
    y = x[8000 * 4:8000 * 6]; ton = g(2000, y); alles = math.sqrt(sum(v * v for v in y) / len(y)); rest = math.sqrt(max(0, alles ** 2 - ton ** 2 / 2)); print(f"{m.name}: {len(x)/8000:.1f} s, {m.stat().st_size} Byte, Anrufer {ton:.0f}, Ansage {rest:.0f}")
    if not 20 < len(x) / 8000 < 80 or ton < 2000 or rest < 500: f.append(f"{m.name}: Inhalt")
if MUSEUM:
    m = max(g(1300, x[i:i + 4000]) for i in range(8000 * 30, len(x) - 4000, 8000)); print(f"Ton des Museums im zweiten Anruf: {m:.0f}"); f += [] if m > 1500 and "Zeitansage vom Museum" in t and "Museums getrennt" in t else ["Museum"]
if (d / "run/telefon/accounts").stat().st_mode & 0o77: f.append("Kennwortdatei lesbar")
if gespeichert or not (d / "run/telefon/ohr").is_fifo(): f.append("Ton des Anrufers wurde gespeichert")
csvs = [p.read_text() for p in sorted(ziel.glob("*.csv"))]
if len(csvs) != 2 or "Taste (ton);2" not in csvs[1] or "Station;technik" not in csvs[1] or csvs[0].count(";Taste") != 2 or csvs[1].count(";Taste") != (28 if MUSEUM else 2): f.append(f"Messprotokoll {csvs}")
if ende[0]: f.append(f"Ende mit {ende[0]}")
print("FEHLER " + "; ".join(f) if f else "OK: Anmeldung, zwei Anrufe, zwei Mitschnitte", d); sys.exit(bool(f))
