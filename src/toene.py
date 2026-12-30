#!/usr/bin/env python3
"""Tastentoene (MFV) aus dem Ton des Anrufers erkennen. Reines Python, 8000 Hz, mono, 16 Bit. Es wird nichts gespeichert.
Noetig, weil die FRITZ!Box manche Tasten nur als Ton durchreicht und nicht als eigene Meldung.
Pruefen mit einer Aufnahme: toene.py AUFNAHME.wav"""
import array, math, sys
TIEF, HOCH, FELD = (697, 770, 852, 941), (1209, 1336, 1477), ("123", "456", "789", "*0#")
N, SCHRITT = 208, 104                                        # 26 ms Fenster, alle 13 ms
FAKTOR = [2 * math.cos(2 * math.pi * f / 8000) for f in TIEF + HOCH]

class Tonwahl:
    """hoeren(bytes) liefert die Tasten, die in diesem Stueck neu gedrueckt wurden. Ein gehaltener Ton zaehlt einmal."""
    def __init__(self): self.rest = b""; self.puffer = array.array("h"); self.kandidat = None; self.folge = self.pause = 0; self.taste = None
    def hoeren(self, b):
        b = self.rest + b; n = len(b) & ~1; self.rest = b[n:]; self.puffer.frombytes(b[:n]); neu = []; i = 0
        while i + N <= len(self.puffer):
            k = self.fenster(self.puffer[i:i + N]); i += SCHRITT
            self.folge = self.folge + 1 if k and k == self.kandidat else 1; self.kandidat = k
            if k:
                if self.folge >= 2:
                    if k != self.taste: self.taste = k; neu.append(k)
                    self.pause = 0
            else:
                self.pause += 1
                if self.pause >= 2: self.taste = None        # erst nach 26 ms Ruhe zaehlt dieselbe Taste erneut
        del self.puffer[:i]; return neu
    @staticmethod
    def fenster(x):
        e = sum(v * v for v in x)
        if e < N * 10000: return None                        # zu leise: Rechenzeit sparen
        p = []
        for c in FAKTOR:                                     # Goertzel: Anteil jeder der sieben Frequenzen an der Gesamtleistung
            a = b = 0.0
            for v in x: a, b = v + c * a - b, a
            p.append(2 * (a * a + b * b - c * a * b) / (N * e))
        t, h = p[:4], p[4:]; r, s = max(t), max(h)
        if r + s < .7 or r < .08 or s < .08: return None     # ein Tastenton besteht fast nur aus genau zwei Frequenzen
        if sorted(t)[-2] > r / 3 or sorted(h)[-2] > s / 3: return None
        return FELD[t.index(r)][h.index(s)]

if __name__ == "__main__":
    import wave
    with wave.open(sys.argv[1]) as w:
        if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, 8000): sys.exit("Bitte 8000 Hz, mono, 16 Bit")
        d = Tonwahl(); print("".join(k for _ in range(0, w.getnframes(), 160) for k in d.hoeren(w.readframes(160))))
