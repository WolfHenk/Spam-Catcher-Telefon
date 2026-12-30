"""Selbst erzeugte Musik: gemeinfreie Kompositionen als Spieluhr. Nur die Landpartie besteht aus echten Aufnahmen."""
import math, array, random
RATE = 8000
def ton(buf, start, hz, laut, aus=1.6):
    n0 = int(start * RATE)
    for i in range(int(aus * RATE)):
        if n0 + i >= len(buf): break
        t = i / RATE
        buf[n0 + i] += laut * min(1, t / .004) * math.exp(-3.2 * t) * (math.sin(2*math.pi*hz*t) + .35 * math.exp(-4*t) * math.sin(4*math.pi*hz*t) + .12 * math.exp(-9*t) * math.sin(6*math.pi*hz*t))
def hz(n): return 440 * 2 ** ((n - 69) / 12)
N = dict(c=72, d=74, e=76, f=77, g=79, a=81, h=83, C=84)
def spiele(melodie, viertel, akkorde=(), auftakt=0.0, mal=1):
    noten = [(x[0], float(x[1:])) for x in melodie.split()]
    lang = sum(d for _, d in noten)
    buf = [0.0] * int((lang * mal * viertel + 2) * RATE)
    for w in range(mal):
        t = w * lang
        for n, d in noten:
            if n != "-": ton(buf, t * viertel, hz(N[n]), .5)
            t += d
        for i, ak in enumerate(akkorde):
            for j, x in enumerate(ak): ton(buf, (w * lang + auftakt + 3 * i + j) * viertel, hz(x), .16)
    s = max(map(abs, buf)); return array.array("h", (int(v / s * 14000) for v in buf))
T, S, D = (60, 64, 67), (60, 65, 69), (59, 62, 67)
def modem():
    """Nachgeahmter Verbindungsaufbau, ohne echten 2100-Hz-Antwortton: sonst koennten Vermittlung oder FRITZ!Box auf Fax umschalten."""
    z, out, ph = random.Random(8718), [], 0.0
    def t(hz, s, laut=.5, am=0):                     # Ton oder Gleitton, durchgehende Phase
        nonlocal ph
        n = int(s * RATE)
        for i in range(n):
            f = hz if not isinstance(hz, tuple) else hz[0] + (hz[1] - hz[0]) * i / n
            ph += 2 * math.pi * f / RATE; out.append(laut * math.sin(ph) * (1 - am * (.5 + .5 * math.sin(2 * math.pi * 15 * i / RATE))))
    def pause(s): out.extend([0.0] * int(s * RATE))
    def daten(a, b, s, laut=.45):                    # Umtastung zwischen zwei Toenen
        for _ in range(int(s * 300)): t(z.choice((a, b)), 1 / 300, laut)
    def rauschen(s, laut):
        g = [z.uniform(500, 3000) for _ in range(24)]; p = [0.0] * 24
        for i in range(int(s * RATE)):
            if i % 13 == 0: k = z.randrange(24); p[k] += z.choice((1, 2, 3)) * math.pi / 2
            out.append(laut * sum(math.sin(2 * math.pi * f * i / RATE + q) for f, q in zip(g, p)) / 6)
    pause(.5); t(1950, 1.8, .5, .3); pause(.15); daten(980, 1180, 1.0); daten(1650, 1850, 1.0); pause(.1)
    for _ in range(2): t((600, 2600), .25); t((2600, 900), .2); t(1200, .3); pause(.08)
    rauschen(1.2, .35); t(2400, .35); t(1200, .35); rauschen(4.5, .5); pause(.7)
    daten(980, 1180, .5); rauschen(1.5, .4); t((1800, 500), .5); pause(1.2)
    return array.array("h", (int(max(-1, min(1, v)) * 15000) for v in out))
MORSE_TEXT = "SIE WERDEN HIER NUR VERAEPPELT. IHR ANRUF IST SO NUTZLOS WIE AMUESANT FUER DIE, DIE IHN SPAETER ABHOEREN. AM BESTEN SIE LEGEN AUF."
MORSE = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ.,", ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. .-.-.- --..--".split()))
def morse(text=MORSE_TEXT, bpm=50, hz=800):
    """Punkt = 6 s / bpm (PARIS), Strich 3, Pausen 1 / 3 / 7 Punkte, weiche Flanken von 5 ms gegen Tastklicks."""
    p, out = 6 / bpm, []
    def ton(s): n = int(s * RATE); out.extend(int(11500 * min(1, i / 40, (n - 1 - i) / 40) * math.sin(2 * math.pi * hz * i / RATE)) for i in range(n))
    def pause(s): out.extend([0] * int(s * RATE))
    for wort in text.split():
        for z in wort:
            for e in MORSE[z]: ton(p * (3 if e == "-" else 1)); pause(p)
            pause(2 * p)
        pause(4 * p)
    return array.array("h", out)
def datei(name):
    """Fertige Tondatei (8000 Hz, mono, 16 Bit), hier die Landpartie aus echten Aufnahmen"""
    import pathlib, wave
    with wave.open(str(pathlib.Path(__file__).parent / name)) as w: return array.array("h", w.readframes(w.getnframes()))
def alle():
    return {
     # Johannes Brahms, Wiegenlied op. 49 Nr. 4 (1868)
     "wiegenlied": spiele("e.5 e.5 g1.5 e.5 e1 g2 e.5 g.5 C1 h1.5 a.5 a1 g1 d.5 e.5 f1 d1 d.5 e.5 f2 d.5 f.5 h.5 a.5 g1 h1 C2 c.5 c.5 "
        "C2 a.5 f.5 g2 e.5 c.5 f1 g1 a1 g2 c.5 c.5 C2 a.5 f.5 g2 e.5 c.5 f1 e1 d1 c2", .78, [T, T, T, T, D, D, D, T, S, T, S, T, S, T, D, T], 1, 2),
     # Ludwig van Beethoven, Ode an die Freude (1824)
     "freude": spiele("e1 e1 f1 g1 g1 f1 e1 d1 c1 c1 d1 e1 e1.5 d.5 d2 e1 e1 f1 g1 g1 f1 e1 d1 c1 c1 d1 e1 d1.5 c.5 c2", .5),
     # Freiton: 425 Hz, 1 s Ton, 4 s Pause
     "freiton": array.array("h", (int(7000 * math.sin(2*math.pi*425*i/RATE)) if i % (5*RATE) < RATE else 0 for i in range(19 * RATE))),
     "modem": modem(), "morse": morse(), "natur": datei("natur.wav"), "kassette": datei("kassette.wav"), "bandsalat": datei("bandsalat.wav"),
     "ton": array.array("h", (int(9000 * min(1, i/80, (3200-i)/80) * math.sin(2*math.pi*1000*i/RATE)) for i in range(3200))),
    }
