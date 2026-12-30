#!/usr/bin/env python3
"""Schreibt den Menuebaum lesbar als BAUM.md, immer passend zu menue.py."""
import menue as M
z = ["# Spam-Catcher-Telefon – welche Ansage wann kommt", "", "Erzeugt von `baum.py` aus `menue.py`, nicht von Hand ändern.", "",
     f"Überall gilt: 0 = Hauptmenü, Stern = ein Schritt zurück, unbelegte Taste = `{M.UNBELEGT}`, {M.FRIST} s Stille = `{M.STILLE}`. "
     f"{M.HEKTIK_TASTEN} Tasten in {M.HEKTIK_ZEIT} s führen der Reihe nach zu {', '.join(f'`{x}`' for x in M.HEKTIK)}. "
     f"Rund {M.ZUFALL_ANTEIL:.0%} der Tasten landen stattdessen bei `{M.ZUFALL}`. Nach {M.MAX_GESPRAECH//60} min kommt `{M.ENDE}`.", ""]
for n, s in M.STATIONEN.items():
    z += [f"## {n}", "", f"> {s['text'] or ('(jetzt wird aufgenommen)' if 'aufnehmen' in s else '(die eigene Nachricht, leiernd)' if 'abspielen' in s else '(nur Geräusch)' if 'klang' in s else '(nur Zeitansage)')}" + (f" *[Musik/Ton: {s['klang']}]*" if "klang" in s else "") + (" *[Zeitansage]*" if s.get("zeit") else ""), ""]
    z += [f"- Taste {k} → `{x}`" for k, x in s.get("tasten", {}).items()]
    if "jede" in s: z.append(f"- jede Taste → `{s['jede']}`")
    if "danach" in s: z.append("- danach: " + ("**auflegen**" if s["danach"] is None else "zurück zur vorigen Station" if s["danach"] == M.HIER else f"`{s['danach']}`"))
    if "aufnehmen" in s: z.append(f"- Ende mit Raute, nach 10 s Stille oder {s['frist']} s; war nichts zu hören → `{s['leer']}`")
    if "schweigen" in s: z.append(f"- {s.get('frist', M.FRIST)} s Stille → `{s['schweigen']}`")
    z.append("")
open("BAUM.md", "w").write("\n".join(z)); print("OK: BAUM.md")
