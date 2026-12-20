"""Оновлює блок ринкових даних <script id="live"> в index.html.
Запуск: python update_live.py [шлях до index.html]
Друкує JSON з новими значеннями; код виходу 0 — файл змінено, 2 — даних замало, файл не чіпали."""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta

PATH = sys.argv[1] if len(sys.argv) > 1 else "index.html"
UA = {"User-Agent": "solar-mining-page-updater/1.0", "Accept": "application/json"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return json.load(r)

def tryget(fn):
    try:
        return fn()
    except Exception as e:
        print("skip:", e, file=sys.stderr)
        return None

new = {}
new["btc"] = tryget(lambda: round(get("https://mempool.space/api/v1/prices")["USD"]))
if not new["btc"]:
    new["btc"] = tryget(lambda: round(get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")["bitcoin"]["usd"]))
new["diff"] = tryget(lambda: round(get("https://mempool.space/api/v1/mining/hashrate/3d")["currentDifficulty"] / 1e12, 2))
new["zec"] = tryget(lambda: round(get("https://api.coingecko.com/api/v3/simple/price?ids=zcash&vs_currencies=usd")["zcash"]["usd"], 1))
new["znet"] = tryget(lambda: round(float(get("https://api.blockchair.com/zcash/stats")["data"]["hashrate_24h"]) / 1e9, 1))
new["rate"] = tryget(lambda: round(get("https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&json")[0]["rate"], 2))

LIM = {"btc": (1e3, 1e7), "diff": (10, 5000), "zec": (1, 1e5), "znet": (.5, 5000), "rate": (20, 200)}
new = {k: v for k, v in new.items() if v is not None and LIM[k][0] <= v <= LIM[k][1]}

s = open(PATH, encoding="utf-8").read()
m = re.search(r'(<script id="live" type="application/json">)(.*?)(</script>)', s, re.S)
old = json.loads(m.group(2))
if len(new) < 3:
    print(json.dumps({"ok": False, "got": new}, ensure_ascii=False))
    sys.exit(2)
old.update(new)
try:
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Kyiv")
except Exception:
    tz = timezone(timedelta(hours=2))
old["updated"] = datetime.now(tz).isoformat(timespec="minutes")
old["note"] = "Автооновлення: mempool.space, CoinGecko, Blockchair, НБУ"
blob = json.dumps(old, ensure_ascii=False).replace("<", "\\u003c")
s = s[:m.start(2)] + blob + s[m.end(2):]
open(PATH, "w", encoding="utf-8").write(s)
print(json.dumps({"ok": True, **old}, ensure_ascii=False))
