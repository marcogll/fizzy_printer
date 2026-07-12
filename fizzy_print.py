#!/usr/bin/env python3
import json, os, time, sqlite3, requests, io, tempfile, subprocess, struct
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

CONFIG = json.load(open(os.path.dirname(__file__) + "/config.json"))
API = CONFIG["api_url"]
TOKEN = CONFIG["token"]
SLUG = CONFIG["account_slug"]
PRINTER = CONFIG["printer_name"]
INTERVAL = CONFIG["interval_minutos"] * 60
ALERTA_HORAS = CONFIG["horas_para_recordatorio"]
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/json"}

DB = sqlite3.connect(os.path.dirname(__file__) + "/printed.db")
DB.execute("""CREATE TABLE IF NOT EXISTS printed (
    card_id TEXT PRIMARY KEY, title TEXT, printed_at TEXT, notified_24h INTEGER DEFAULT 0
)""")

def escpos_qr(url):
    data = url.encode("utf-8")
    buf = b""
    buf += b"\x1d(k\x04\x00\x31\x41\x32\x00"  # modelo QR 2
    buf += b"\x1d(k\x03\x00\x31\x43\x04"        # tamaño 4
    buf += b"\x1d(k\x03\x00\x31\x45\x31"        # error correction M
    pl = len(data) + 3
    buf += b"\x1d(k" + struct.pack("<H", pl) + b"1P0" + data  # store data
    buf += b"\x1d(k\x03\x00\x31\x51\x30"        # print QR
    return buf

def wrap(text, max_chars):
    lines = []
    while len(text) > max_chars:
        idx = text.rfind(" ", 0, max_chars + 1)
        if idx < 1: idx = max_chars
        lines.append(text[:idx])
        text = text[idx:].lstrip()
    if text: lines.append(text)
    return lines

def escpos_ticket(card, recordatorio=False):
    now = datetime.now(ZoneInfo("America/Monterrey")).strftime("%d/%m/%Y %H:%M")
    t = card["title"]
    url = card.get("url", "")
    tags = card.get("tags", [])

    buf = b"\x1b\x40"
    buf += b"\x1b\x61\x01"

    if recordatorio:
        buf += b"\x1b\x21\x08! RECORDATORIO !\n\x1b\x21\x00"
        buf += b"_" * 32 + b"\n"

    buf += b"\x1b\x21\x08soul:23\n\x1b\x21\x00"
    buf += b"_" * 32 + b"\n"

    # title wrapped
    buf += b"\x1b\x21\x02"
    for line in wrap(t, 28):
        buf += line.encode("utf-8") + b"\n"
    buf += b"\x1b\x21\x00"

    # tags with icon
    if tags:
        tagline = " #" + " #".join(tags)
        for line in wrap(tagline, 30):
            buf += line.encode("utf-8") + b"\n"

    buf += now.encode() + b"\n"
    if url:
        buf += escpos_qr(url) + b"\n"
    buf += b"_" * 32 + b"\n"
    buf += b"\n\n\n\n\n\n"
    buf += b"\x1d\x56\x00"
    return buf

def imprimir(card, recordatorio=False, reintentos=3):
    data = escpos_ticket(card, recordatorio)
    for i in range(reintentos):
        tmp = tempfile.NamedTemporaryFile(suffix=".bin", delete=False)
        tmp.write(data)
        tmp.close()
        r = subprocess.run(["lp", "-d", PRINTER, "-o", "raw", tmp.name], capture_output=True, text=True)
        os.unlink(tmp.name)
        if r.returncode == 0:
            print(f"  OK #{card['number']}")
            return
        print(f"  Reintento {i+1} #{card['number']}: {r.stderr.strip()}")
        time.sleep(2)
    print(f"  FALLO #{card['number']}")

def ciclo():
    cards = requests.get(f"{API}/{SLUG}/cards", headers=HEADERS, timeout=10).json()
    ahora = datetime.now(timezone.utc)
    n = 0
    for c in cards:
        if c["closed"] or not c.get("column"): continue
        if not DB.execute("SELECT 1 FROM printed WHERE card_id=?", (c["id"],)).fetchone():
            imprimir(c)
            DB.execute("INSERT INTO printed VALUES (?,?,?,0)", (c["id"], c["title"], ahora.isoformat()))
            n += 1
            time.sleep(3)
    for c in cards:
        if c["closed"] or not c.get("column"): continue
        r = DB.execute("SELECT printed_at, notified_24h FROM printed WHERE card_id=?", (c["id"],)).fetchone()
        if not r: continue
        if ahora - datetime.fromisoformat(r[0].replace("Z","+00:00")) >= timedelta(hours=ALERTA_HORAS) and not r[1]:
            imprimir(c, True)
            DB.execute("UPDATE printed SET notified_24h=1 WHERE card_id=?", (c["id"],))
    DB.commit()
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {n} nuevas")

if __name__ == "__main__":
    print("Monitor Fizzy raw -> XP-58IIH")
    while True:
        try: ciclo()
        except Exception as e: print(f"Error: {e}")
        time.sleep(INTERVAL)
