#!/usr/bin/env python3
"""
Fragt den Online-Status des Kecks Network Servers ab und schreibt eine
aktuelle Team-Status-Tabelle zwischen die Marker in der README.md.

Benoetigt: pip install mcstatus
"""

import re
import sys

from mcstatus import JavaServer

SERVER_ADDRESS = "kecks-network.mctun.net"
README_PATH = "README.md"

# Rolle -> Minecraft-Name. Reihenfolge bestimmt die Reihenfolge in der Tabelle.
TEAM = [
    ("Owner", "Kecks_Kruemmel"),
    ("Manager", "Jecrafter"),
    ("Admin", "Drr_Benjii"),
    ("Developer", "Tobias86825"),
]

START_MARKER = "<!-- TEAM-STATUS:START -->"
END_MARKER = "<!-- TEAM-STATUS:END -->"


def get_online_players() -> tuple[set[str], bool] | None:
    """(Namen online kleingeschrieben, Liste vollstaendig?). None heisst: unbekannt."""
    try:
        status = JavaServer.lookup(SERVER_ADDRESS, timeout=10).status()
    except Exception as exc:  # Server offline, Timeout, DNS
        print(f"Konnte Serverstatus nicht abfragen: {exc}", file=sys.stderr)
        return None
    sample = status.players.sample or []
    names = {p.name.casefold() for p in sample}
    return names, len(names) >= status.players.online


def build_table(result: tuple[set[str], bool] | None) -> str:
    online_players, complete = result if result is not None else (set(), False)
    cells = []
    for role, name in TEAM:
        if name.casefold() in online_players:
            status = "🟢 Online"
        elif complete:
            status = "🔴 Offline"
        else:
            status = "⚪ Unbekannt"
        cells.append(
            f'<td align="center" width="25%">'
            f'<img src="https://mc-heads.net/avatar/{name}/96" width="72" alt="{name}"><br>'
            f"<b>{name}</b><br><sub>{role}</sub><br>{status}</td>"
        )
    return "<table>\n<tr>\n" + "\n".join(cells) + "\n</tr>\n</table>"


def update_readme(table: str) -> bool:
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{table}\n{END_MARKER}"

    if not pattern.search(content):
        print("Marker nicht gefunden, README wird nicht veraendert.", file=sys.stderr)
        return False

    new_content = pattern.sub(replacement, content)

    if new_content == content:
        return False

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)
    return True


def main() -> None:
    online_players = get_online_players()
    table = build_table(online_players)
    changed = update_readme(table)
    print("README aktualisiert." if changed else "Keine Aenderung noetig.")


if __name__ == "__main__":
    main()
