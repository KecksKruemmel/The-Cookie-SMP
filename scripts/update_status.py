#!/usr/bin/env python3
"""
Fragt den Online-Status des Kecks Network Servers ab und schreibt baut
daraus team.svg. Der Workflow legt die Datei in den Branch status.

Benoetigt: pip install mcstatus
"""

import base64
import os
import sys
import urllib.request

from mcstatus import JavaServer

SERVER_ADDRESS = "kecks-network.mctun.net"

# Rolle -> Minecraft-Name. Reihenfolge bestimmt die Reihenfolge in der Tabelle.
TEAM = [
    ("Owner", "Kecks_Kruemmel"),
    ("Manager", "Jecrafter"),
    ("Admin", "Drr_Benjii"),
    ("Developer", "Tobias86825"),
]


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


DEFS = (
    '<defs><linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff4d6"/>'
    '<stop offset=".25" stop-color="#f59a10"/><stop offset=".5" stop-color="#3a1a08"/>'
    '<stop offset=".75" stop-color="#ffb84a"/><stop offset="1" stop-color="#aab4cf"/></linearGradient>'
    '<radialGradient id="bg" cx=".35" cy="0" r="1"><stop offset="0" stop-color="#3a1a08"/>'
    '<stop offset=".7" stop-color="#0c0709"/><stop offset="1" stop-color="#050406"/></radialGradient></defs>'
)


def avatar(name: str) -> str:
    """Kopf als Data URI, weil SVG in <img> keine externen Bilder laden darf."""
    try:
        req = urllib.request.Request(
            f"https://mc-heads.net/avatar/{name}/96",
            headers={"User-Agent": "kecks-network-status"},
        )
        with urllib.request.urlopen(req, timeout=10) as res:
            data = base64.b64encode(res.read()).decode()
        return f'<image x="64" y="16" width="72" height="72" href="data:image/png;base64,{data}"/>'
    except Exception as exc:
        print(f"Avatar {name} nicht geladen: {exc}", file=sys.stderr)
        return '<rect x="64" y="16" width="72" height="72" rx="8" fill="#30363d"/>'


def build_svg(result: tuple[set[str], bool] | None) -> str:
    online_players, complete = result if result is not None else (set(), False)
    cards = []
    for i, (role, name) in enumerate(TEAM):
        if name.casefold() in online_players:
            status, color = "Online", "#3fb950"
        elif complete:
            status, color = "Offline", "#f85149"
        else:
            status, color = "Unbekannt", "#8b949e"
        cards.append(
            f'<g transform="translate({i * 200},0)">'
            f'<rect x="6" y="4" width="188" height="172" rx="20" fill="url(#bg)" stroke="url(#rim)" stroke-width="3"/>'
            f"{avatar(name)}"
            f'<text x="100" y="114" fill="#ffd98a" font-weight="bold">{name}</text>'
            f'<text x="100" y="135" fill="#8b949e" font-size="12">{role}</text>'
            f'<circle cx="60" cy="155" r="5" fill="{color}"/>'
            f'<text x="106" y="160" fill="{color}">{status}</text></g>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(TEAM) * 200}" height="180" '
        f'viewBox="0 0 {len(TEAM) * 200} 180" font-family="Segoe UI,Helvetica,Arial,sans-serif" '
        f'font-size="15" text-anchor="middle">' + DEFS + "".join(cards) + "</svg>\n"
    )


def main() -> None:
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "team.svg"), "w", encoding="utf-8") as f:
        f.write(build_svg(get_online_players()))


if __name__ == "__main__":
    main()
