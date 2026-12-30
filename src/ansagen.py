#!/usr/bin/env python3
"""Erzeugt alle Ansagen. Aufruf: ansagen.py STIMME.onnx ZIELORDNER   (braucht piper-tts)
Unveraenderte Texte werden nicht neu gesprochen. Ergebnis: *.wav (8000 Hz, mono, 16 Bit) und dauer.json."""
import array, hashlib, json, pathlib, sys, tempfile, wave
import klang, menue as M
RATE, NACHLAUF = 8000, 6

def sprich(stimme, text, tempo):
    """Sprechen und auf Telefonqualitaet bringen: 200-3500 Hz, 8000 Hz, einheitlich laut."""
    import numpy as np
    from piper_tts import SynthesisConfig
    with tempfile.TemporaryDirectory() as t:
        with wave.open(f"{t}/a.wav", "wb") as w: stimme.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=tempo))
        with wave.open(f"{t}/a.wav") as w: rate = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
    assert rate == 16000, "Stimme muss 16000 Hz haben"
    k = np.arange(-200, 201); tief = lambda f: 2 * f / rate * np.sinc(2 * f / rate * k)
    y = np.convolve(x, (tief(3500) - tief(200)) * np.hamming(401), "same")[::2]
    return array.array("h", (y / np.abs(y).max() * 20600).astype("<i2").tobytes())

if __name__ == "__main__":
    f = M.pruefen()
    if f: sys.exit("ABBRUCH\n" + "\n".join(f))
    from piper_tts import PiperVoice
    st = PiperVoice.load(sys.argv[1]); z = pathlib.Path(sys.argv[2]); z.mkdir(parents=True, exist_ok=True)
    musik, dauer, stand = klang.alle(), {}, {}
    alt = json.loads((z / "stand.json").read_text()) if (z / "stand.json").exists() else {}
    altd = json.loads((z / "dauer.json").read_text()) if (z / "dauer.json").exists() else {}
    for n, (text, k, rest) in {**{n: (s["text"], s.get("klang"), s.get("frist", M.FRIST) + NACHLAUF) for n, s in M.STATIONEN.items()}, **{n: (t, None, 0) for n, t in M.ZEIT.items()}}.items():
        merk = stand[n] = hashlib.sha256(repr((text, k, rest, sys.argv[1])).encode()).hexdigest()
        fertig = M.STATIONEN.get(n, {}).get("aufnahme")
        if fertig: merk = stand[n] = merk + hashlib.sha256(pathlib.Path(fertig).read_bytes()).hexdigest()
        if alt.get(n) == merk and (z / f"{n}.wav").exists(): dauer[n] = altd[n]; continue
        # Satzweise sprechen, damit nach jedem Satz eine ruhige Pause bleibt
        d = array.array("h")
        if fertig:
            with wave.open(fertig) as w: d += array.array("h", w.readframes(w.getnframes()))
        for satz in () if fertig else filter(None, (x.strip() for x in text.replace("? ", "?|").replace(". ", ".|").split("|"))):
            d += sprich(st, satz, 1.0 if n.startswith("z_") else 1.15) + array.array("h", bytes(0 if n.startswith("z_") else 2 * int(.35 * RATE)))
        if k: d += array.array("h", bytes(RATE if text else 0)) + musik[k]
        dauer[n] = round(len(d) / RATE, 3)
        with wave.open(str(z / f"{n}.wav"), "wb") as w: w.setparams((1, 2, RATE, 0, "NONE", "")); w.writeframes(d.tobytes() + bytes(2 * RATE * rest))
    for x in z.glob("*.wav"):
        if x.stem not in dauer and x.stem not in ("stille", "z_ton"): x.unlink()
    with wave.open(str(z / "z_ton.wav"), "wb") as w: w.setparams((1, 2, RATE, 0, "NONE", "")); w.writeframes(musik["ton"].tobytes())
    with wave.open(str(z / "stille.wav"), "wb") as w: w.setparams((1, 2, RATE, 0, "NONE", "")); w.writeframes(bytes(2 * RATE * 30))
    (z / "dauer.json").write_text(json.dumps(dauer)); (z / "stand.json").write_text(json.dumps(stand))
    print(f"OK: {len(dauer)} Ansagen, Stationen zusammen {sum(dauer[n] for n in M.STATIONEN)/60:.1f} min")
