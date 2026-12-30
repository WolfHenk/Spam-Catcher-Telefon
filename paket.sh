#!/bin/sh
# Baut spam-catcher-telefon_VERSION_all.deb. Braucht nur dpkg-deb.
set -e
cd "$(dirname "$0")"; V=0.3.0; N=spam-catcher-telefon; B=$(mktemp -d); trap 'rm -rf "$B"' EXIT; P=$B/$N
(cd src && python3 -B menue.py && python3 -B test_ablauf.py)
install -d $P/DEBIAN $P/usr/share/$N/ansagen $P/usr/share/doc/$N $P/etc/$N $P/usr/lib/systemd/system
install -m644 src/start.py src/steuerung.py src/menue.py src/toene.py $P/usr/share/$N/
install -m755 src/soundkarte $P/usr/share/$N/
install -m644 src/ansagen/*.wav src/ansagen/dauer.json $P/usr/share/$N/ansagen/
install -m644 src/spam-catcher.conf $P/etc/$N/; install -m644 src/$N.service $P/usr/lib/systemd/system/
install -m644 README.md $P/usr/share/doc/$N/README.md; install -m644 LICENSE $P/usr/share/doc/$N/copyright
printf '%s (%s) stable; urgency=low\n\n  * Tasten werden auch am Ton erkannt: Bei manchen Anrufern meldet die FRITZ!Box nur die erste Taste (ab Debian 13).\n  * Ansagen neu gesprochen, kurze Sätze sind besser zu verstehen.\n  * Eigene Ansagen in /etc/spam-catcher-telefon/ansagen ersetzen die mitgelieferten.\n  * Messprotokoll: auf Wunsch eine CSV-Datei je Gespräch, ohne Ton.\n  * Der Spaziergang führt jetzt durch echte Natur.\n  * Leitungsstörungen liegen mindestens fünf Minuten auseinander.\n\n -- Wolfram Henkel <53425543+WolfHenk@users.noreply.github.com>  %s\n' $N $V "$(LC_ALL=C date -R)" | gzip -9n > $P/usr/share/doc/$N/changelog.gz
echo /etc/$N/spam-catcher.conf > $P/DEBIAN/conffiles
cat > $P/DEBIAN/control <<C
Package: $N
Version: $V
Architecture: all
Maintainer: Wolfram Henkel <53425543+WolfHenk@users.noreply.github.com>
Installed-Size: $(du -sk $P/usr | cut -f1)
Depends: python3 (>= 3.11), baresip-core (>= 1.0.0), coreutils, kmod, sox, libsox-fmt-mp3, tzdata, adduser, systemd
Section: comm
Priority: optional
Homepage: https://github.com/WolfHenk/Spam-Catcher-Telefon
Description: Telefon, das Werbeanrufer in einem endlosen Menü beschäftigt
 Meldet sich als IP-Telefon an einer FRITZ!Box an und nimmt Werbeanrufe
 entgegen. Der Anrufer landet in einem immer verwickelteren Sprachmenü.
 .
 Die Rufnummer ist danach für normale Anrufer nicht mehr brauchbar.
 Auf Wunsch werden Gespräche als MP3 gespeichert (ab Werk aus).
C
cat > $P/DEBIAN/postinst <<'C'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
  getent passwd spam-catcher >/dev/null || adduser --system --group --no-create-home --home /nonexistent --quiet spam-catcher
  chown root:spam-catcher /etc/spam-catcher-telefon/spam-catcher.conf; chmod 640 /etc/spam-catcher-telefon/spam-catcher.conf
  if [ -d /run/systemd/system ]; then systemctl daemon-reload; fi
  [ -n "$2" ] || systemctl enable --quiet spam-catcher-telefon.service || true
  if grep -Eq '^[[:space:]]*KENNWORT[[:space:]]*=[[:space:]]*[^[:space:]]' /etc/spam-catcher-telefon/spam-catcher.conf; then
    if [ -d /run/systemd/system ] && systemctl is-enabled --quiet spam-catcher-telefon.service; then systemctl restart spam-catcher-telefon.service || true; fi
  else
    echo "Spam-Catcher-Telefon: Bitte jetzt Benutzername und Kennwort des IP-Telefons eintragen:"
    echo "  sudo nano /etc/spam-catcher-telefon/spam-catcher.conf"
    echo "  sudo systemctl restart spam-catcher-telefon"
  fi
fi
C
cat > $P/DEBIAN/prerm <<'C'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
  if [ -d /run/systemd/system ]; then systemctl stop spam-catcher-telefon.service || true; fi
  systemctl disable --quiet spam-catcher-telefon.service || true
fi
C
cat > $P/DEBIAN/postrm <<'C'
#!/bin/sh
set -e
if [ -d /run/systemd/system ]; then systemctl daemon-reload || true; fi
if [ "$1" = purge ]; then
  rm -rf /var/lib/spam-catcher-telefon; rm -rf /etc/spam-catcher-telefon
  if getent passwd spam-catcher >/dev/null && command -v deluser >/dev/null; then deluser --quiet --system spam-catcher || true; fi
fi
C
chmod 755 $P/DEBIAN/postinst $P/DEBIAN/prerm $P/DEBIAN/postrm; chmod -R u=rwX,go=rX $P/usr $P/etc
mkdir -p releases; dpkg-deb --root-owner-group -Zxz --build $P releases/${N}_${V}_all.deb; (cd releases && sha256sum ${N}_${V}_all.deb > ${N}_${V}_all.deb.sha256); ls -l releases
