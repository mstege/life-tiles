# life-tiles

Rendert live ein iPhone-Wallpaper (1170×2532) mit einer Kachel pro Tag der verbleibenden Lebenszeit.
Gefüllte Kachel = gelebter Tag. Leere Kachel = verbleibender Tag.

## Defaults

- `START_DATE` = `2025-02-26`
- `YEARS` = `15`
- → 5478 Tage, Grid 50 × 110

## Endpoints

- `GET /` — Textstatus (start, end, total, lived, remaining)
- `GET /wallpaper.png` — PNG 1170×2532, jedes Mal frisch gerendert (`Cache-Control: no-store`)
- `GET /health` — Healthcheck

## Lokal testen

```bash
pip install -r requirements.txt
python main.py
# → http://localhost:8000/wallpaper.png
```

## GitHub Push

Lokal ist bereits `git init` + Initial Commit gemacht. Auf github.com ein leeres Repo `life-tiles` erstellen, dann:

```bash
cd /path/to/life-tiles
git remote add origin git@github.com:<user>/life-tiles.git
git push -u origin main
```

## Railway Deploy

1. Auf Railway: **New Project → Deploy from GitHub repo** → `life-tiles` wählen
3. Railway erkennt Python via Nixpacks automatisch, Startkommando steht in `railway.json` / `Procfile`
4. Optional unter **Variables** überschreiben: `START_DATE`, `YEARS`, `COLS`, `BG`, `FG`
5. Unter **Settings → Networking → Generate Domain** eine öffentliche URL erzeugen
6. URL testen: `https://<deine-domain>.up.railway.app/wallpaper.png`

## Apple Shortcut (täglich Wallpaper setzen)

Shortcut „Set Life Wallpaper":

1. **Get Contents of URL** → `https://<deine-domain>.up.railway.app/wallpaper.png`
2. **Set Wallpaper** → „Contents of URL", Display: Lock Screen + Home Screen, „Show Preview": aus

Automation (Shortcuts → Automation → +):

- **Time of Day** → z.B. 06:00, Täglich, „Run Immediately", „Notify When Run": aus
- Action: **Run Shortcut** → „Set Life Wallpaper"

Hinweis iOS: „Set Wallpaper" funktioniert nur via Shortcut-Action zuverlässig, wenn Live-Photo/Perspektiv-Zoom aus ist. Bei Fehlern einmal manuell durch die Action gehen.

## ENV-Variablen

| Name         | Default       | Bedeutung                         |
|--------------|---------------|-----------------------------------|
| `START_DATE` | `2025-02-26`  | Startdatum (ISO)                  |
| `YEARS`      | `15`          | Prognose-Jahre                    |
| `COLS`       | `50`          | Spalten im Grid                   |
| `BG`         | `#ffffff`     | Hintergrundfarbe                  |
| `FG`         | `#000000`     | Kachelfarbe (fill + outline)      |
| `PORT`       | `8000`        | wird von Railway gesetzt          |

## Stack

Flask + Pillow + gunicorn. Kein State, keine DB — alles wird pro Request berechnet.
