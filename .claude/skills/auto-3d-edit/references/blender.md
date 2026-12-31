# Blender: Werte und Fallen

## Einrichten
Blender läuft als Python-Paket: `python -m venv bl && bl/bin/pip install bpy numpy scipy opencv-python-headless OpenEXR`. Nur Prozessor, daher Auflösung 720x1280, 12 bis 16 Samples, OpenImageDenoise. Beim Hochrechnen auf 1080x1920 fällt das kaum auf, weil Schneefall und Korn erst danach dazukommen.

## Umgebung
- HDRI als Welt, 8k wenn es im Bild sichtbar ist. Sättigung senken (Schnee: 0.42), Stärke etwa 0.45, zusätzliche Lampen nur schwach.
- Winterwald: `snowy_forest_path_01`, Tannen `fir_tree_01`, Boden `snow_02`.
- Tannen: die Objekte mit `_LOD0` nehmen und als Instanzen verteilen (300 Stück passen in 15 GB). Kahle Stämme bis zum Kronenansatz im Boden versenken, dann reichen die Äste bis unten.
- Schnee auf Zweigen über die Normale (oben weiß) plus Rauschen mischen, Alpha der Nadeln beibehalten.
- Fremde `.blend`-Dateien nur mit `use_scripts_auto_execute=False` laden.
- Dunst aus dem Mist-Pass, nicht mit der Tiefe verwechseln.

## Metalliclack (Opal- oder Stahlblau)
Metallic 0.88, Roughness 0.30, Klarlack 1.0 mit IOR 1.75 und Roughness 0.008. Farbe nach Blickwinkel: von vorne (.200,.285,.365), Mitte (.135,.195,.258), flach (.095,.138,.190). Feine Flocken über Voronoi 1400. Helle Lichtkanten und dunkle Flanken machen es echt.

## Lichter
Tagfahrlicht schmal und nach außen dünner werdend, Emission 3 bis 4. Zu dick und zu hell sieht nach Spielzeug aus.

## Kamera
Brennweite 38 bis 46 mm bei 24 mm Sensorhöhe, Blende f/7, Kamerahöhe 0,4 bis 1,2 m. Immer prüfen, dass bei Totalen das ganze Auto im Bild ist.

## Schneefall
`scripts/look.py`, Funktion `snow`: 3D-Flocken mit Tiefe, Verdeckung und Bewegungsunschärfe, erst nach dem Rendern. Klein und dicht (0.0019), Flocken näher als 1,1 m weglassen. Eingefrorene Flocken in Vorlagebildern vorher entfernen.

## Aus einem Bild eine Kamerafahrt
Auto mit GrabCut ausschneiden (Unterkante und Reifen von Hand ergänzen, sonst helle Ränder), Hintergrund dahinter auffüllen, beide Ebenen getrennt mit eigener Tiefe verschieben. Boden-Tiefe folgt aus der Kamerahöhe.

## Netz und Quellen
Gesperrte Seiten über die Umgebung freigeben lassen, ein kurzer Satz mit Grund genügt. Wikimedia bremst schnell: Abstand halten, bei 429 nicht schneller probieren.
