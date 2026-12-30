---
name: auto-3d-edit
description: Baut realistische Car-Edits für TikTok (Hochformat, 60 fps, Schnitt auf den Beat), wenn es keine selbst gefilmten Clips gibt - aus Bildern des Nutzers, freien Fotos und 3D-Renderings mit Blender. Immer nutzen, wenn der Nutzer einen neuen Edit zu einem Automodell will ("nächster Edit wird ein ...", "mach einen Edit mit einem Ferrari", "CWorld"), wenn ein Auto in 3D gebaut, umgefärbt oder in eine Umgebung wie Schnee, Regen oder Nacht gesetzt werden soll, oder wenn ein Render "nicht echt" aussieht. Enthält die Perspektiven-Checkliste, nach der fehlende Ansichten beim Nutzer erfragt werden. Für eigene gefilmte Clips stattdessen auto-edit.
---

# Realistische Auto-Edits ohne eigene Clips

Ziel: Es soll aussehen, als hätte jemand das Auto wirklich gefilmt. Die Erfahrungen stammen aus den Edits 06 (Jesko) und 07 (Speedtail). Die meiste Zeit ging damals verloren, weil Vorlagen erst kamen, als schon gerendert wurde. Darum steht das Klären von Look und Perspektiven ganz vorne.

## 1. Zuerst klären, alles in einer Nachricht

1. **Zielbild:** ein Bild, das zeigt, wie es am Ende aussehen soll (Farbe, Ort, Licht).
2. **Perspektiven:** Liste unten mit dem vergleichen, was da ist, und dem Nutzer **von selbst genau sagen, was fehlt**. Das hat er ausdrücklich gewünscht.
3. **Song:** Bildschirmaufnahme mit Ton, 15 bis 20 s und mindestens 10 s nach dem Drop. Normal, langsamer oder tiefer?
4. **Extras:** Emblem, Logo, Schrift.

Hat er nichts davon, trotzdem weitermachen: erst selbst suchen, Annahmen nennen, ein Standbild zeigen.

### Perspektiven-Checkliste

| Ansicht | Wofür | Wichtigkeit |
|---|---|---|
| Schräg vorne, ganzes Auto | Drop, Ende | Pflicht |
| Schräg hinten, ganzes Auto, Licht an | Rücklichtform, nach dem Drop | Pflicht |
| Scheinwerfer nah, Licht an | Anfang | Pflicht |
| Seite, ganzes Auto | Proportionen | Pflicht |
| Rad vorne und Rad hinten nah | oft verschieden! | wichtig |
| Front gerade, Haube von oben | Luftschlitze, Emblem | wichtig |
| Heck gerade | Diffusor, Schriftzug | gut |
| Innenraum | Nahaufnahme | gut |

So fragen: "Mir fehlen noch: Heck mit Licht und Hinterrad nah. Am besten ein Video, in dem jemand einmal ums Auto geht, im Hochformat." Ein einziges Rundgang-Video vom echten Auto ist mehr wert als zehn Fotos. Vor dem Modellieren besorgen, nicht danach.

## 2. Material wählen, von echt nach unecht

1. **Bilder des Nutzers im Ziel-Look:** mit Tiefe versehen und als Kamerafahrt nutzen. Sieht am echtesten aus, Bewegung aber klein halten (etwa 0,4 m seitlich, 1 m nach vorne).
2. **Fertiges, genaues 3D-Modell** mit passender Lizenz (CC0 oder CC BY mit Namensnennung). Keine Kopien von Modellen mit eingeschränkter Lizenz. Sketchfab verlangt ein Konto: Kann der Nutzer keins haben, kein Umgehen der Altersgrenze vorschlagen, höchstens ein Elternteil mit eigenem Konto.
3. **Selbst gebautes Modell:** geht, ist in Nahaufnahmen aber erkennbar. Das ehrlich sagen.

Fotos und Videos anderer nur als Vorlage zum Ansehen verwenden, solange die Lizenz nichts anderes erlaubt.

## 3. Umgebung und Licht: der größte Hebel

Künstliche Lampen und ein leerer Raum verraten ein Render sofort, weil sich im Lack nichts spiegelt. Darum von Anfang an fotografierte Umgebungen (HDRI), Oberflächen und Pflanzen von Poly Haven nehmen (CC0): `scripts/polyhaven.py`. Details, Lack- und Kamerawerte: `references/blender.md`, vor dem Bau lesen.

## 4. Auto gegen das echte prüfen

Bild für Bild vergleichen: Form des Tagfahrlichts, Rücklicht (eine Leiste oder zwei?), Zusatzbremslicht, Luftschlitze, Felgen vorne und hinten, Fugen, Zierleisten. Alles Abweichende notieren und beheben, **bevor** das lange Rendern beginnt.

Embleme: Hintergrund freistellen und als eigene Form auf den Lack setzen. Ein Bild mit schwarzem Rechteck fällt sofort auf.

## 5. Freigabe holen, dann rendern

1. Alle Kameras klein vorrendern (360x640, wenige Samples) und als Übersicht ansehen.
2. Dem Nutzer ein Standbild zeigen. Erst nach seinem Okay lang rendern.
3. Nur 15 Bilder pro Sekunde rendern und mit Tiefe auf 60 umrechnen. Das spart etwa drei Viertel der Zeit.
4. Im Hintergrund starten, mit Neustart nach Absturz, und schon fertige Bilder überspringen.
5. Zeit aus den ersten drei Bildern messen und nennen. Richtwert auf 4 Kernen: 50 s pro Bild in 720x1280, rund 2,5 h für 160 Bilder.
6. Ändert sich der Look, alte Bilder in einen anderen Ordner verschieben, sonst mischen sich zwei Looks.

## 6. Song

- `scripts/slow.sh ein.mov aus.wav 0.85` macht langsamer und tiefer.
- `scripts/beat.py aus.wav` liefert Tempo, Bass-Einsätze und den Drop. Bei klarem Takt genau, bei unregelmäßigem Bass (Latin, Reggaeton) unsicher: Caliente ergab 107 bis 112 statt 110,5. Bei Sicherheit unter 0,25 das Originaltempo nachschlagen, mal Tempofaktor rechnen (130 x 0,85 = 110,5) und ab dem Drop gegen die Bass-Einsätze prüfen.
- Aufnahme nach dem Drop zu kurz: taktgenau wiederholen, mit 12 ms Überblendung.
- Rechte klären und sagen, dass TikTok den Ton stummschalten kann.

## 7. Schnitt (etwa 14 s)

- 0 bis Drop, 8 Schläge: dunkel, Licht flackert an, Details, nur Rücklicht, kurz schwarz.
- Drop: ganzes Auto mit leichtem Zoom, Stoß und Blitz.
- Danach: Details auf jedem Schlag, Totalen länger. Höchstens 3 Blitze pro Sekunde.
- Ende: ganzes Auto, dann das Logo des Nutzers nur kurz.
- Leichtes Handkamera-Wackeln, Tiefenunschärfe, Korn, Glühen an Lichtern. Zu glatt wirkt künstlich. Mehr Bilder pro Sekunde machen nur flüssiger, nicht echter.

## 8. Abgabe

Fertiges Video selbst prüfen: Standbild aus jeder Szene, Länge, Ton, Schnitte auf dem Schlag. Dann senden, mit ehrlicher Angabe der Schwächen. **Gepostet wird erst nach ausdrücklichem Go**, mit KI-Kennzeichnung und nötigen Namensnennungen.

Das vollständige Beispiel liegt im Projekt unter `speedtail-3d/` (`anim.py` rendert, `edit.py` schneidet, `pic.py` macht aus einem Bild eine Kamerafahrt).
