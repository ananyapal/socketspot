"""SocketSpot — run with streamlit run app.py."""

from datetime import datetime
from html import escape
from pathlib import Path

import streamlit as st

from data_loader import load_data
from recommendations import recommend_seats

DATA = Path(__file__).with_name("data.csv")

STYLE = """
<style>
.ss {color:#39291f; font: 1rem/1.5 system-ui,sans-serif; overflow-wrap:anywhere}
.ss h1,.ss h2 {font-family:Georgia,serif; color:inherit; padding:0; margin:0}
.ss h1 {font-size:clamp(2.3rem,6vw,3.5rem); line-height:1.15}
.ss h2 {font-size:1.55rem; line-height:1.3}
.ss small {font-size:.86rem}
.ss.panel {background:#faf6ef; border:1px solid #e9dfd2; border-radius:18px; padding:1.25rem}
.ss.hero {background:#38271f; color:#fff8ed; padding:1.6rem}
.ss .tag {font-size:.76rem; letter-spacing:.14em; font-weight:700; color:#fac997}
.ss .grid {display:grid; grid-template-columns:repeat(4,1fr); gap:.65rem}
.ss .metric {background:#fffdfa; padding:.85rem; border-radius:12px}
.ss .metric b {display:block; font-size:1.65rem}
.ss .cards {grid-template-columns:repeat(5,1fr); margin-top:1rem}
.ss .card {padding:.7rem .35rem; text-align:center; border-radius:12px}
.ss .card b {display:block; font-size:1.1rem}
.ss .taken {background:#e6dfda; color:#564a42}
.ss .free {background:#f9e6c9; color:#714415}
.ss .power,.ss.match {background:#e1eee5; color:#174a38}
.ss .busy,.ss.backup {background:#f7e1d7; color:#793722}
.ss .group {margin-top:.75rem}
.ss .id {display:inline-block; background:#ffffffbf; border-radius:7px; padding:.25rem .6rem;
 margin:0 .35rem .35rem 0; font-weight:700}
.ss .line {display:flex; justify-content:space-between; gap:1rem; margin-top:1rem}
.ss .track {margin-top:.35rem; border-radius:6px; background:#e7ded2; overflow:hidden}
.ss .fill {height:10px; background:#346751}
@media(max-width:720px){
.ss .grid {grid-template-columns:repeat(2,1fr)}
.ss.panel {padding:1rem}
}
</style>
"""


def show_choices(rows, title, style):
    """Keep engine order, grouping seats that share an explanation."""
    groups = {}
    for row in rows:
        groups.setdefault(row["reason"], []).append(row["seat_id"])
    content = ""
    for reason, ids in groups.items():
        chips = "".join(f'<span class="id">{escape(s)}</span>' for s in ids)
        content += f'<div class="group">{chips}<div>{escape(reason)}</div></div>'
    st.html(f'<section class="ss panel {style}"><h2>{title} · {len(rows)}</h2>{content}</section>')


def show_overview(seats, ready):
    taken = sum(row["occupied"] for row in seats)
    enabled = sum(row["charging_access"] for row in seats)
    metrics = [
        ("Occupancy", f"{taken / len(seats):.0%}"),
        ("Vacant seats", len(seats) - taken),
        ("Charging access", enabled),
        ("Charging ready", len(ready)),
    ]
    tiles = "".join(f'<div class="metric"><small>{name}</small><b>{value}</b></div>'
                    for name, value in metrics)
    st.html(f'<section class="ss panel"><div class="grid">{tiles}</div></section>')

    cards = ""
    for seat in sorted(seats, key=lambda s: s["seat_id"]):
        if seat["occupied"]:
            style, label = "taken", "Occupied"
        elif seat["seat_id"] in ready:
            style, label = "power", "Charging ready"
        elif seat["charging_access"]:
            style, label = "busy", "Vacant · plug busy"
        else:
            style, label = "free", "Vacant · no plug"
        cards += (f'<div class="card {style}"><b>{escape(seat["seat_id"])}</b>'
                  f'<small>{label}</small></div>')
    st.html(f"""<section class="ss panel"><h2>Seat availability</h2>
        <small>{taken} of {len(seats)} seats occupied · Sorted by ID, not physical location</small>
        <div class="grid cards">{cards}</div></section>""")

    bars = ""
    for access, label in [(True, "With charging access"), (False, "Without charging access")]:
        group = [s for s in seats if s["charging_access"] == access]
        count = sum(s["occupied"] for s in group)
        if not group:
            bars += f'<div class="line">{label}<b>No seats</b></div>'
            continue
        rate = count / len(group)
        bars += f"""<div class="line">{label}<b>{count}/{len(group)} · {rate:.1%}</b></div>
            <div class="track"><div class="fill" style="width:{rate:.3%}"></div></div>"""
    st.html(f'<section class="ss panel"><h2>Occupancy by charging access</h2>{bars}</section>')


def snapshot_label(key):
    return datetime.strptime(" ".join(key), "%Y-%m-%d %H:%M").strftime("%d %b %Y · %H:%M IST")


def main():
    st.set_page_config(page_title="SocketSpot", page_icon="☕")
    st.html(STYLE)
    st.html("""<header class="ss panel hero"><div class="tag">CAFÉ SEAT FINDER</div>
        <h1>SocketSpot</h1>Find a seat for your next work session.</header>""")
    try:
        rows, errors, warnings = load_data(DATA)
    except (OSError, ValueError) as exc:
        st.error("Could not load data.csv. Check the file and its column headings.")
        st.text(str(exc))
        return

    if errors or warnings:
        with st.expander("CSV validation · all snapshots", expanded=True):
            if errors:
                st.error("Invalid records were excluded. Counts cover valid seats only.")
                st.text("\n".join(errors))
            if warnings:
                st.warning("These unusual observations were retained.")
                st.text("\n".join(warnings))
    if not rows:
        st.info("No valid observations to display.")
        return

    snapshots = {}
    for row in rows:
        key = (row["observation_date"], row["observation_time_ist"])
        snapshots.setdefault(key, []).append(row)
    keys = sorted(snapshots, reverse=True)
    selected = keys[0]
    if len(keys) > 1:
        selected = st.selectbox("Observation snapshot", keys, format_func=snapshot_label)
    seats = snapshots[selected]
    st.markdown(f"**Observed {snapshot_label(selected)}**  \n"
                "This is a recorded snapshot. Seat and socket availability may have changed.")
    required = st.toggle("Charging required", value=True)

    # Reuse the engine's strict matches for the charging metric in both modes.
    strict = recommend_seats(seats, charging_required=True)
    result = strict if required else recommend_seats(seats, charging_required=False)
    ready = {row["seat_id"] for row in strict["recommendations"]}
    if result["status"] == "fully_occupied":
        st.info("All observed seats were occupied at this time.")
    elif result["status"] == "charging_unavailable":
        st.warning("No vacant seat had a free socket. The alternatives below cannot provide charging.")
    if result["recommendations"]:
        show_choices(result["recommendations"], "Recommended seats", "match")
    if result["fallbacks"]:
        show_choices(result["fallbacks"], "Fallbacks · no available charging", "backup")
    show_overview(seats, ready)


if __name__ == "__main__":
    main()
