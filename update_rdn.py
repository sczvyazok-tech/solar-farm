"""Погодинні ціни РДН (ринок «на добу наперед», ОЕС України) з сайту ДП «Оператор ринку».
Запуск: python update_rdn.py index.html rdn_data.json
- докачує відсутні дні за останні 365 днів + сьогодні й завтра (якщо вже опубліковано);
- зберігає всі ціни в rdn_data.json;
- записує зведення в <script id="rdn"> у index.html.
Код виходу 0 — успіх, 2 — не вдалося отримати жодних даних."""
import json, os, re, sys, time, urllib.parse, urllib.request, http.cookiejar
from datetime import date, datetime, timedelta, timezone

PAGE = sys.argv[1] if len(sys.argv) > 1 else "index.html"
STORE = sys.argv[2] if len(sys.argv) > 2 else "rdn_data.json"
BASE = "https://www.oree.com.ua/index.php"
REF = BASE + "/control/results_mo/DAM"
MAX_NEW = int(os.environ.get("RDN_MAX_NEW", "400"))

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H = {"User-Agent": "Mozilla/5.0 (solar-farm-page)", "X-Requested-With": "XMLHttpRequest", "Referer": REF}

def req(url, data=None):
    r = urllib.request.Request(url, data=data, headers=H, method="POST" if data is not None else "GET")
    with op.open(r, timeout=30) as f:
        return f.read()

def day_prices(d):
    """24 погодинні ціни, грн/МВт·год, або None, якщо даних немає."""
    ds = d.strftime("%d.%m.%Y")
    res = req(BASE + "/PXS/get_pxs_res", urllib.parse.urlencode({"day": ds}).encode()).decode("utf-8", "replace")
    m = re.search(r'hdata_link"\s+value="([^"]+)"', res)
    if not m:
        return None
    raw = json.loads(req(BASE + "/PXS/get_pxs_hdata/" + m.group(1), b""))
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw.get("html", "")))
    rows = re.findall(r"\b(\d{1,2}) \1 (\d+(?:\.\d+)?) ", txt)
    p = [None] * 24
    for h, v in rows:
        h = int(h)
        if 1 <= h <= 24 and p[h - 1] is None:
            p[h - 1] = float(v)
    if any(x is None for x in p):
        return None
    return p

try:
    req(REF)
except Exception as e:
    print("skip index:", e, file=sys.stderr)

store = {}
if os.path.exists(STORE):
    store = json.load(open(STORE, encoding="utf-8"))

today = (datetime.now(timezone.utc) + timedelta(hours=2)).date()
want = [today + timedelta(days=1), today] + [today - timedelta(days=i) for i in range(1, 366)]
new = 0
for d in want:
    k = d.isoformat()
    if k in store and d < today:
        continue
    if new >= MAX_NEW:
        break
    try:
        p = day_prices(d)
    except Exception as e:
        print("skip", k, e, file=sys.stderr)
        p = None
    new += 1
    if p:
        store[k] = p
    time.sleep(0.35)

cut = (today - timedelta(days=400)).isoformat()
store = {k: v for k, v in sorted(store.items()) if k >= cut}
if not store:
    print(json.dumps({"ok": False}))
    sys.exit(2)
json.dump(store, open(STORE, "w", encoding="utf-8"), separators=(",", ":"))

keys = sorted(store)
last = keys[-30:]
# середні по календарних місяцях × годинах за останні 365 днів
yr = [k for k in keys if k >= (today - timedelta(days=365)).isoformat()]
prof = [[0.0] * 24 for _ in range(12)]
cnt = [0] * 12
for k in yr:
    m = int(k[5:7]) - 1
    cnt[m] += 1
    for h in range(24):
        prof[m][h] += store[k][h]
prof = [[round(v / cnt[m]) if cnt[m] else None for v in prof[m]] for m in range(12)]
out = {
    "updated": datetime.now(timezone(timedelta(hours=2))).isoformat(timespec="minutes"),
    "days": [[k, [round(x, 2) for x in store[k]]] for k in last],
    "prof": prof, "cnt": cnt, "from": yr[0] if yr else None, "to": yr[-1] if yr else None,
}
s = open(PAGE, encoding="utf-8").read()
blob = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
pat = re.compile(r'<script id="rdn" type="application/json">.*?</script>', re.S)
tag = '<script id="rdn" type="application/json">' + blob + "</script>"
s = pat.sub(lambda _: tag, s, count=1) if pat.search(s) else s.replace('<script id="live"', tag + '\n<script id="live"', 1)
open(PAGE, "w", encoding="utf-8").write(s)
print(json.dumps({"ok": True, "days": len(store), "new": new, "last": keys[-1]}))
