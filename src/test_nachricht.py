#!/usr/bin/env python3
"""Zwei echte Anrufe ohne FRITZ!Box: eine Nachricht von Verwandten, eine mit Bandsalat. Aufruf: test_nachricht.py [ORDNER mit start.py]"""
import array, math, os, pathlib, re, subprocess, sys, time, wave
q = pathlib.Path(__file__).parent / "test_anruf.py"; t = q.read_text(); a = t.index("    if MUSEUM:"); b = t.index("finally:"); c = t.index("log.seek(0)")
t = t[:a] + '''
    def warte(s, n=1, sek=70):
        ende = time.time() + sek
        while (d / "log").read_text().count("Station " + s + "\\n") < n:
            if time.time() > ende: raise SystemExit(f"FEHLER: {s} kam nicht\\n" + (d / "log").read_text())
            time.sleep(.1)
    def taste(k): befehl("sndcode", k)
    befehl("dial", "sip:spam.falle@127.0.0.1:15060"); warte("haupt"); time.sleep(1); taste("4"); warte("verwandt"); time.sleep(1); taste("1"); warte("verbinden_frage"); time.sleep(1); taste("2"); warte("aufnahme_v"); time.sleep(6); taste("#"); warte("nachricht_danke_v"); time.sleep(12)
    befehl("dial", "sip:spam.falle@127.0.0.1:15060"); warte("haupt", 2); time.sleep(1); taste("3"); warte("sonstige"); time.sleep(1); taste("4"); warte("aufnahme_1"); time.sleep(5); taste("#"); warte("aufnahme_2"); time.sleep(7); taste("#"); warte("wiedererkannt"); time.sleep(1); taste("2"); warte("stimmbruch"); time.sleep(2); befehl("hangup"); time.sleep(3)
    befehl("dial", "sip:spam.falle@127.0.0.1:15060"); warte("haupt", 3); time.sleep(1); taste("4"); warte("verwandt", 2); time.sleep(1); taste("1"); warte("verbinden_frage", 2); time.sleep(1); taste("1"); warte("ludwig"); time.sleep(1)
    [(taste(k), time.sleep(.4)) for k in "010204"]; warte("falsch"); warte("ludwig", 2); time.sleep(1); [(taste(k), time.sleep(.4)) for k in "010203"]; warte("durchstellen"); warte("durchstellen_fehler"); warte("nachricht_v", 2); time.sleep(1); befehl("hangup"); time.sleep(2)      # das Telefon **610 ist besetzt
''' + t[b:c] + '''
t = (d / "log").read_text(); print(t); f = []; mp3 = sorted((d / "nachrichten").iterdir())
if [re.sub(r".*_", "", x.name) for x in mp3] != ["Verwandte.mp3", "Nachricht.mp3"]: f.append(f"Dateien {mp3}")
for m, soll in zip(mp3, (6, 13)):
    subprocess.run(["sox", str(m), "-r", "8000", "-b", "16", "-c", "1", str(d / "m.wav")], check=True)
    with wave.open(str(d / "m.wav")) as w: x = array.array("h", w.readframes(w.getnframes()))
    g = lambda hz: abs(sum(v * complex(math.cos(2 * math.pi * hz * i / 8000), math.sin(2 * math.pi * hz * i / 8000)) for i, v in enumerate(x[8000:24000]))) / 8000
    print(f"{m.name}: {len(x)/8000:.1f} s, Anrufer {g(2000):.0f}, Signalton {g(1000):.0f}")
    if not soll - 1.5 < len(x) / 8000 < soll + 1.5 or g(2000) < 2000 or g(1000) > 300: f.append(f"{m.name}: Inhalt")
rest = [str(p) for p in (d / "stand").rglob("*") if p.is_file()] + [str(p) for p in (d / "run").rglob("wiedergabe.wav")]
if rest: f.append(f"uebrig geblieben {rest}")
if "010203" in t or "GEHEIME DURCHWAHL" not in t: f.append("Durchwahl nicht erkannt oder verraten")
r = (d / "anrufer/log").read_text(errors="replace"); print("Weitergabe:", *re.findall(r"(?m)^(?:Refer-To|Referred-By):.*", r)[:2], "| Neuer Anruf:", *re.findall("INVITE sip:[*]+610[^ ]*", r)[:1])
if "Referred-By: <sip:spam.falle@" not in r or "INVITE sip:**610@" not in r: f.append("Weitergabe")
kurz = ["an" if x == "/x.exe?r=GetObject(%22A%20B%22).State(true)" else "aus" if x == "/aus?geheim=1" else x for x in gerufen]; print("Webhook:", *kurz)
if kurz != ["aus", "an", "an", "aus", "an", "aus", "an", "aus"] or "geheim=1" in t: f.append("Webhook")
if "Traceback" in t: f.append("Traceback")
print("FEHLER " + "; ".join(f) if f else "OK: zwei Nachrichten", d); sys.exit(bool(f))
'''
t = t.replace("MITSCHNITT=Ja", "MITSCHNITT=nein\\nWEBHOOK_BEGINN=http://127.0.0.1:15055/x.exe?r=GetObject(\\\"A B\\\").State(true)\\nWEBHOOK_ENDE=http://127.0.0.1:15055/aus?geheim=1\\nDURCHWAHL=ja\\nDURCHWAHL_CODE=010203\\nDURCHWAHL_ZIEL=**610\\nNACHRICHTEN=ja\\nNACHRICHTEN_ORDNER={d}/nachrichten").replace("MESSPROTOKOLL=ja", "MESSPROTOKOLL=nein").replace("range(8000 * 120)", "range(8000 * 240)")
t = "\n".join(z for z in t.split("\n") if "for s, a, b in" not in z and "x[int(s * 8000)" not in z).replace("MUSEUM = os.path.exists", "MUSEUM = False and os.path.exists")
t = t.replace('["baresip", "-f", str(o)]', '["baresip", "-s", "-f", str(o)]')
z = '        if not t.startswith("REGISTER"): continue\n'; assert z in t
t = t.replace(z, '''        if t.startswith("INVITE"): s.sendto(("SIP/2.0 486 Busy Here\\r\\n" + "".join(z + "\\r\\n" for z in t.split("\\r\\n") if re.match(r"(Via|From|Call-ID|CSeq):", z, re.I)) + re.search(r"(?m)^To:.*$", t)[0].strip() + ";tag=box\\r\\nContent-Length: 0\\r\\n\\r\\n").encode(), von)
''' + z)
import http.server, threading
gerufen = []
class H(http.server.BaseHTTPRequestHandler):                                   # nachgebaute Steckdose, der zweite Aufruf misslingt
    def do_GET(self): gerufen.append(self.path); self.send_response(500 if len(gerufen) == 2 else 200); self.end_headers()
    def log_message(self, *x): pass
threading.Thread(target=http.server.HTTPServer(("127.0.0.1", 15055), H).serve_forever, daemon=True).start()
exec(compile(t, str(q), "exec"))
