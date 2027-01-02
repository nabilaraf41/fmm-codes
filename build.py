"""Rebuilds index.html from the public code list on fcmobileforum.com (hourly GitHub Action). Made by FC Mobile Mania."""
import datetime as dt, html, json, re, urllib.request
from pathlib import Path
import codespage

URL = "https://fcmobileforum.com/fcmobile-redeem-codes"
UA = "FMM-code-page/1.0 (+https://nabilaraf41.github.io/fmm-codes/)"
HERE = Path(__file__).resolve().parent
STATE = HERE / "codes.json"


def active():
    page = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "ignore")
    start, end = page.find("Active Codes"), page.find("Expired Codes")
    if start < 0 or end < 0:
        raise RuntimeError("layout changed")
    out = []
    for box in re.split(r'class="[^"]*codeBox[^"]*"', page[start:end])[1:]:
        code = re.search(r"redeemCode=([A-Za-z0-9]+)", box)
        reward = re.search(r'codeReward[^"]*">([^<]+)<', box)
        date = re.search(r'codeDate[^"]*">([^<]+)<', box)
        if code:
            out.append({"code": code.group(1).upper(), "reward": html.unescape(reward.group(1)).strip() if reward else "Free reward",
                        "date": html.unescape(date.group(1)).strip() if date else ""})
    return out


if __name__ == "__main__":
    st = json.loads(STATE.read_text(encoding="utf-8"))
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=6)))
    act = active()
    live = {c["code"] for c in act}
    for c in act:
        st["seen"].setdefault(c["code"], {"first_seen": now.date().isoformat(), "seen_at": now.isoformat(timespec="minutes"), **c}).pop("expired_on", None)
    for code, c in st["seen"].items():  # first run it drops off the site's active list = its expiry date
        if code not in live:
            c.setdefault("expired_on", now.date().isoformat())
    STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False), encoding="utf-8")
    codespage.STATE = STATE
    write = lambda name, text: (HERE / name).write_text(text, encoding="utf-8", newline="\n")
    english = codespage.page(codespage.latest(5, act))
    try:
        import languages
        for name, text in languages.pages(english).items():
            write(name, text)
    except Exception as ex:  # a translation problem must never stop new codes
        write("index.html", english); print(f"::warning::languages kept as they were: {type(ex).__name__}: {ex}")
    print("active:", [c["code"] for c in act])
    try:  # the codes page must never wait for, or break on, the cards page
        import cardspage
        write("cards.html", cardspage.page(now))
    except Exception as ex:
        print(f"::warning::cards page kept as it was: {type(ex).__name__}: {ex}")
    day = now.date().isoformat()
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + "".join(f"<url><loc>{codespage.SITE}{p}</loc><lastmod>{day}</lastmod></url>" for p in ("", "cards.html", "play.html", "guide.html", "bn.html", "hi.html", "pt.html", "id.html")) + "</urlset>\n")
