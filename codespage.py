"""FMM codes page: live codes in green, expired ones in red with their dates, FMM logo colours, social links."""
import html, json
from pathlib import Path

STATE = Path(__file__).resolve().parent / "codes.json"
REDEEM = "https://redeem.fcm.ea.com"
SITE = "https://nabilaraf41.github.io/fmm-codes/"
GUIDE = "https://www.instagram.com/reel/DNkK_7ET65b/"  # our own "How to redeem code in FC Mobile" Reel
CHANNEL = "https://www.instagram.com/channel/AbbkN4AUe5QMeHYt/"
IG = "linear-gradient(45deg,#F58529,#DD2A7B,#8134AF)"
LINKS = [  # (name, small text, icon, icon colour, url)
    ("Telegram", "New codes first", "✈️", "#229ED9", "https://t.me/fcmobilemania"),
    ("Instagram", "@fc_fmm", "📸", IG, "https://www.instagram.com/fc_fmm/"),
    ("YouTube", "Daily Shorts", "▶", "#FF0000", "https://www.youtube.com/@FC_FMM"),
    ("Facebook Page", "FC Mobile Mania", "👍", "#1877F2", "https://www.facebook.com/61577183936749"),
    ("Facebook Group", "Join the players", "👥", "#1877F2", "https://www.facebook.com/groups/5916184738491385/"),
]
ICONS = [("draft", "draft"), ("rank", "rankup"), ("gem", "gems"), ("coin", "coins"), ("fc point", "tokens"), ("token", "tokens"),
         ("shard", "tokens"), ("pack", "pack"), ("player", "player"), ("ovr", "player")]  # reward word -> icons/<name>.webp


def latest(n=5, active=None):
    """Live codes first (newest first), then the most recently expired ones; n in total."""
    seen = json.loads(STATE.read_text(encoding="utf-8")).get("seen", {}) if STATE.exists() else {}
    live = {c["code"] for c in (active or [])}
    rows = [{**c, "live": c["code"] in live} for c in seen.values() if len(c.get("reward", "")) > 2]  # no test codes ("x")
    rows.sort(key=lambda c: c.get("first_seen", ""), reverse=True)
    rows.sort(key=lambda c: c.get("expired_on") or "", reverse=True)
    rows.sort(key=lambda c: not c["live"])
    return rows[:n]


def nice(d):
    import datetime as dt
    try:
        return dt.date.fromisoformat(d).strftime("%d %b %Y")
    except Exception:
        return d or ""


NAV = [("", "Codes"), ("cards.html", "Cards"), ("play.html", "Play"), ("guide.html", "Guide")]


def content(name):
    """A data file of the FMM repo, or {} when it is not there (the codes page must always build)."""
    import os
    try:
        return json.loads((Path(os.environ.get("FMM_DIR", Path(__file__).resolve().parent / "_fmm")) / "content" / name).read_text(encoding="utf-8"))
    except Exception:
        return {}


def head(title, desc, path, h1, h1red, side="", extra=""):
    e = html.escape
    url = SITE + path
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}preview.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="logo.jpg"><link rel="apple-touch-icon" href="icon-192.png"><link rel="manifest" href="manifest.json"><meta name="theme-color" content="#08080a">
<link rel="stylesheet" href="style.css">{extra}
</head><body><div class="wrap">
<header><img class="logo" src="logo.jpg" alt="FMM logo" width="52" height="52"><div><h1>{h1} <span>{h1red}</span></h1>
<div class="sub">FC Mobile Mania (FMM){'' if path else '<span id="chk"></span>'}</div></div>{side}</header>
<nav>{"".join(f'<a href="{u or "./"}"{' aria-current="page"' if u == path else ""}>{n}</a>' for u, n in NAV)}</nav>"""


def foot():
    fans = content("social.json").get("followers", {})
    count = lambda n: f" · {fans[n.lower().split()[0]]:,} followers" if n in ("Instagram", "YouTube", "Facebook Page") and fans.get(n.lower().split()[0]) else ""
    links = "".join(f"""
  <a class="link" href="{u}" target="_blank" rel="noopener"><span class="ic" style="background:{c}">{i}</span><span><b>{html.escape(n)}</b><small>{html.escape(t)}{count(n)}</small></span></a>"""
                    for n, t, i, c, u in LINKS)
    return f"""
<h2>Follow FMM</h2>
<div class="links">{links}
</div>
<footer>Not affiliated with EA.<span id="vis"></span></footer>
</div>
<script src="site.js"></script>
</body></html>
"""


def posts():
    """Latest Short + latest Instagram posts, as picture links (the pictures are YouTube's own thumbnails)."""
    log, ig = content("posted.json") or [], content("social.json").get("instagram", [])
    pair = {str(x["instagram"]): x["youtube"] for x in log if x.get("instagram") and x.get("youtube")}
    yt = next((x for x in reversed(log) if x.get("youtube") and "trial" not in x.get("type", "")), None)
    e, out = html.escape, []
    pic = lambda v: f"https://i.ytimg.com/vi/{v}/mqdefault.jpg"
    if yt:
        out.append(("▶ Newest Short", yt["caption"].split("\n")[0], f"https://www.youtube.com/shorts/{yt['youtube']}", pic(yt["youtube"])))
    for m in ig:
        if len(out) == 4:
            break
        v = pair.get(str(m["id"]))
        if v and (not yt or v != yt["youtube"]):
            out.append(("📸 Instagram", m["text"], m["url"], pic(v)))
    return "<h2>Newest posts</h2><div class='posts'>" + "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener"><img src="{i}" alt="" width="160" height="90" loading="lazy"><small>{k}</small><b>{e(t)}</b></a>' for k, t, u, i in out) + "</div>" if out else ""


PARTNERS = ["eafc_jacobek08", "__elite.fcm__", "elite_fc.02", "theeliteelastico", "goat_editv", "dfx_eafc"]  # accepted 100+ of our collab posts
DM = "https://ig.me/m/fc_fmm"


def step(n, text, art):
    return f"""<div class="step"><svg viewBox="0 0 160 100" aria-hidden="true"><rect width="160" height="100" fill="#1c1c25"/>{art}</svg><b>{n}.</b> {text}</div>"""


def page(rows):
    e = html.escape

    def card(r):
        code, live = e(r["code"]), r["live"]
        icon = next((i for w, i in ICONS if w in r.get("reward", "").lower()), "pack")
        if live:
            date, end = f"Added {nice(r.get('first_seen'))}", f"""<button class="copy" onclick="cp(this,'{code}')">Copy<small>+ open EA</small></button>"""
            used = f"""<label class="used"><input type="checkbox" data-code="{code}"> I used this</label>"""
        else:
            date = f"Expired {nice(r['expired_on'])}" if r.get("expired_on") else f"Added {nice(r.get('first_seen'))}"
            end, used = '<span class="tag">Expired</span>', ""
        new = f"""<span class="new" data-at="{e(r['seen_at'])}">NEW</span>""" if live and r.get("seen_at") else ""
        return f"""
  <div class="code {'live' if live else 'dead'}"><img class="ico" src="icons/{icon}.webp" alt="" width="40" height="40"><div class="txt"><div class="name">{code}{new}</div>
    <div class="reward">{e(r.get('reward', ''))}</div><div class="date">{e(date)}</div>{used}</div>{end}</div>"""
    live = sum(r["live"] for r in rows)
    cards = "".join(card(r) for r in rows) or '<p class="none">No codes right now. Follow FMM, we post every new code first.</p>'
    faq = [("How do I redeem a code in FC Mobile?", "Copy the code, open redeem.fcm.ea.com, log in with the EA account linked to your game, paste the code and press Redeem. The reward arrives in your in-game mailbox."),
           ("Why is my FC Mobile code not working?", "The code may be expired, already used on your account, typed wrong, or your game may not be linked to the EA account you logged in with."),
           ("How often are the codes checked?", "The list is checked automatically all day, and expired codes are marked in red.")]
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    box = '<rect x="%d" y="%d" width="%d" height="%d" rx="5" fill="%s"/>'
    txt = '<text x="%d" y="%d" fill="%s" font-size="%d" font-weight="700" text-anchor="middle" font-family="sans-serif">%s</text>'
    steps = "".join([
        step(1, "Tap <b>Copy</b> next to a code. EA's page opens by itself.", box % (18, 34, 78, 32, "#2b2b38") + txt % (57, 55, "#fff", 12, "CODE") + box % (102, 34, 42, 32, "#00C853") + txt % (123, 54, "#002b12", 11, "Copy")),
        step(2, "Log in with the <b>same EA account</b> that is linked in your game.", box % (30, 20, 100, 18, "#2b2b38") + txt % (80, 33, "#a9a9b6", 9, "Email") + box % (30, 43, 100, 18, "#2b2b38") + txt % (80, 56, "#a9a9b6", 9, "Password") + box % (30, 67, 100, 18, "#E1062C") + txt % (80, 80, "#fff", 10, "Log in")),
        step(3, "Paste the code and press <b>Redeem</b>.", box % (24, 26, 112, 22, "#fff") + txt % (80, 41, "#111", 12, "CODE") + box % (44, 56, 72, 22, "#E1062C") + txt % (80, 71, "#fff", 11, "REDEEM")),
        step(4, "Open FC Mobile and collect the reward from your <b>mailbox</b>.", '<path d="M45 32h70v42H45z" fill="#2b2b38"/><path d="M45 32l35 25 35-25" fill="none" stroke="#fff" stroke-width="3"/><circle cx="115" cy="32" r="10" fill="#E1062C"/>' + txt % (115, 36, "#fff", 12, "1"))])
    return head("FC Mobile Codes (Working Redeem Codes Today) | FMM",
                "Working FC Mobile redeem codes and rewards, checked all day by FC Mobile Mania (FMM). Copy a code, redeem it on EA, see which ones expired.",
                "", "FC MOBILE", "CODES", extra=f'<script type="application/ld+json">{ld}</script>') + f"""
<div class="bar"><h2>Redeem codes<span>{live} live</span></h2><a class="redeem" href="{REDEEM}" target="_blank" rel="noopener">Redeem on EA ➜</a></div>
<div class="grid">{cards}
</div>
<a class="big" href="{CHANNEL}" target="_blank" rel="noopener">📸 Join our Instagram channel</a>
<a class="big cards" href="cards.html">⚽ Players and Cards ➜</a>
<div class="share" aria-label="Share this page"><a href="https://wa.me/?text=Working%20FC%20Mobile%20codes%3A%20{SITE}" target="_blank" rel="noopener">WhatsApp</a><a href="https://t.me/share/url?url={SITE}&amp;text=Working%20FC%20Mobile%20codes" target="_blank" rel="noopener">Telegram</a><a id="msgr" href="fb-messenger://share?link={SITE}">Messenger</a><button onclick="share(this)">Share</button></div>
<h2>Help</h2>
<details><summary>How to redeem a code, step by step</summary><div class="steps">{steps}</div></details>
<details><summary>Code not working?</summary><ul>
<li><b>Expired:</b> codes only work for a few days. The red ones are over.</li>
<li><b>Already used:</b> most codes work once per account.</li>
<li><b>Wrong account:</b> log in on EA with the account that is linked in your game. No linked account? Link one in the game settings first.</li>
<li><b>Typing mistake:</b> use the Copy button, no spaces before or after.</li>
<li><b>No reward yet:</b> restart the game and check your mailbox.</li>
<li>Still stuck? <a href="{GUIDE}" target="_blank" rel="noopener">Watch our video guide on Instagram</a>.</li></ul></details>
{posts()}
<h2>Partners</h2>
<details><summary>Creators we post with</summary><div class="chips pad">{"".join(f'<a class="chip" href="https://www.instagram.com/{u}/" target="_blank" rel="noopener">@{u}</a>' for u in PARTNERS)}</div></details>
<details><summary>Work with FMM</summary><p class="how pad">Creator? We can post together on Instagram and YouTube. Shop or brand? We can show you to FC Mobile players. <a href="{DM}" target="_blank" rel="noopener">Message us on Instagram</a>.</p></details>""" + foot()
