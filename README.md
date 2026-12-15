# Vaigai Parcel Service (VPS) Tool

A Python command-line utility for validating daily parcel bookings, exporting structured JSON reports, and calculating shortest delivery routes across central Tamil Nadu.

## Setup & Running

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -v
```

## CLI Commands

| Command | What it does | Exit Codes |
| :--- | :--- | :--- |
| `python vps.py summary <bookings.csv>` | Validates bookings CSV and prints valid count, rejected row count, total charge, and service breakdown. | `0` on success; `1` if file is missing |
| `python vps.py export <bookings.csv> <output.json>` | Exports valid parcels, total charge, and rejected row details to a JSON file (creating folders if needed). | `0` on success; `1` if file is missing |
| `python vps.py route <from> <to> [--roads <file>]` | Computes the shortest van route and total distance in km between two towns using Dijkstra's algorithm. | `0` on success (including no route); `1` if file or town is unknown |
