# SocketSpot

**Nine seats were empty. Only two had a free charging socket.**

SocketSpot helps a café customer decide where to sit or move when their laptop needs power. It reads a manually recorded seating snapshot and explains which seats meet the customer's needs.

## Fieldwork and results

At Third Wave Coffee in Vashi, Navi Mumbai, on 17 December 2026, Divyankush, a data analyst, described taking a seat without power on busy days and moving later when a socket became available.

The [20-seat snapshot](data.csv) was recorded around 3:45 PM IST. The [fieldwork notes and photographs](fieldwork.md) document the visit, including the 4:40–5:00 PM follow-up. See [research.md](research.md) for the comparison with existing tools.

| Seating group | Occupied | Occupancy |
|---|---:|---:|
| All observed seats | 11 of 20 | 55% |
| With charging access | 10 of 12 | 83.3% |
| Without charging access | 1 of 8 | 12.5% |

**Charging required ON** — S09 and S12 were vacant with accessible, unused sockets. The seven other vacant seats appear separately as fallbacks.

**Charging required OFF** — All nine vacant seats qualify. S13, S14, S16, S17, S18, S19 and S20 appear first, followed by S09 and S12. This order helps leave charging seats free for people who need them.

## Run locally

Tested on Windows with Python 3.13.1. In PowerShell, clone the repository once. Skip these two commands if you are already in the project folder.

```powershell
git clone https://github.com/ananyapal/socketspot.git
Set-Location socketspot
```

Create the environment, install the app dependency and start the dashboard.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal, usually [localhost:8501](http://localhost:8501). Switch **Charging required** on and off to compare results. Press Ctrl+C in PowerShell to stop the server.

## How it works

1. [data_loader.py](data_loader.py) reads the CSV, checks the headers and converts each row into a seat record. It reports invalid rows and flags unusual observations.
2. [app.py](app.py) groups valid records by date and time. If several snapshots exist, the user chooses one.
3. [recommendations.py](recommendations.py) excludes occupied seats, applies the charging preference and breaks ties by seat ID. It returns recommendations and fallbacks with reasons.
4. The dashboard displays the results, occupancy rates and a seat grid sorted by ID.

## Data and validation

Each row represents one seat at one observation time. Use YYYY-MM-DD for the date, HH:MM in IST for the time and Yes or No for the flags. Use N/A for socket_in_use when charging_access is No.

A vacant seat with a laptop user is inconsistent and is excluded. A vacant seat with a busy socket can be legitimate if someone nearby is using it. The loader flags it for review and the engine excludes it from charging-ready results.

## Run the tests

Install pytest separately in the same environment.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest==9.2.0
.\.venv\Scripts\python.exe -m pytest -v
```

All 28 tests passed locally. [Loader tests](test_data_loader.py) cover malformed records, duplicate seats and invalid timestamps. [Recommendation tests](test_recommendations.py) cover both charging preferences, unavailable sockets, full occupancy, empty inputs and mixed snapshots.

## Limitations

- Seats can change hands after observation. The app cannot reserve seats or verify live availability.
- Seat IDs are observation labels. The grid does not show physical locations.
- A free socket may be faulty. Shared outlets can also make multiple seats appear charging-ready when only one device can plug in.
- One café snapshot cannot establish long-term demand or explain why customers chose particular seats.

## Demo Video

[Watch the three-minute SocketSpot demonstration](SocketSpot-Demo-Final.mp4)