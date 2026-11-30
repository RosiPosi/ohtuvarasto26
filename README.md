# ohtuvarasto26
Ohtu kurssin tehtävät

[![GHA workflow badge](https://github.com/RosiPosi/ohtuvarasto26/actions/workflows/main.yml/badge.svg)](https://github.com/RosiPosi/ohtuvarasto26/actions)

[![codecov](https://codecov.io/github/RosiPosi/ohtuvarasto26/graph/badge.svg?token=3KGXFZV4HE)](https://codecov.io/github/RosiPosi/ohtuvarasto26)

## Warehouse web app

Run the Flask app from the repository root:

```powershell
uv sync
uv run python src/app.py
```

Open <http://127.0.0.1:5000> to create warehouses, view their capacity and
current stock, and add or remove stock. Warehouse data is held in memory while
the app is running and is reset when the process restarts.
