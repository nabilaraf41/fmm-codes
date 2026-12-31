"""FMM codes page: live codes in green, expired ones in red with their dates, FMM logo colours, social links."""
import html, json
from pathlib import Path

STATE = Path(__file__).resolve().parent / "codes.json"
REDEEM = "https://redeem.fcm.ea.com"
LINKS = [  # (name, small text, icon, icon colour, url)
    ("Telegram", "New codes first", "✈️", "#229ED9", "https://t.me/fcmobilemania"),
    ("Instagram", "@fc_fmm", "📸", "linear-gradient(45deg,#F58529,#DD2A7B,#8134AF)", "https://www.instagram.com/fc_fmm/"),
    ("Instagram chat", "Community channel", "💬", "linear-gradient(45deg,#F58529,#DD2A7B,#8134AF)", "https://www.instagram.com/channel/AbbkN4AUe5QMeHYt/"),
    ("YouTube", "Daily Shorts", "▶", "#FF0000", "https://www.youtube.com/@FC_FMM"),
    ("Facebook Page", "FC Mobile Mania", "👍", "#1877F2", "https://www.facebook.com/61577183936749"),
    ("Facebook Group", "Join the players", "👥", "#1877F2", "https://www.facebook.com/groups/5916184738491385/"),
]


def latest(n=5, active=None):
    """Live codes first (newest first), then the most recently expired ones; n in total."""
    seen = json.loads(STATE.read_text(encoding="utf-8")).get("seen", {}) if STATE.exists() else {}
    live = {c["code"] for c in (active or [])}
    rows = [{**c, "live": c["code"] in live} for c in seen.values()]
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


def page(rows, updated):
    e = html.escape

    def card(r):
        if r["live"]:
            date, end = f"Added {nice(r.get('first_seen'))}", f"""<button onclick="cp(this,'{e(r['code'])}')">Copy</button>"""
        else:
            date = f"Expired {nice(r['expired_on'])}" if r.get("expired_on") else f"Added {nice(r.get('first_seen'))}"
            end = '<span class="tag">Expired</span>'
        return f"""
  <div class="code {'live' if r['live'] else 'dead'}"><div class="txt"><div class="name">{e(r['code'])}</div>
    <div class="reward">{e(r.get('reward', ''))}</div><div class="date">{e(date)}</div></div>{end}</div>"""
    live = sum(r["live"] for r in rows)
    cards = "".join(card(r) for r in rows) or '<p class="none">No codes right now. Follow FMM, we post every new code first.</p>'
    links = "".join(f"""
  <a class="link" href="{u}" target="_blank" rel="noopener"><span class="ic" style="background:{c}">{i}</span><span><b>{e(n)}</b><small>{e(t)}</small></span></a>"""
                    for n, t, i, c, u in LINKS)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FC Mobile Codes | FMM</title>
<meta name="description" content="Latest FC Mobile redeem codes and rewards, updated every hour by FC Mobile Mania (FMM).">
<meta property="og:title" content="FC Mobile Codes by FMM"><meta property="og:image" content="https://nabilaraf41.github.io/fmm-codes/logo.jpg">
<link rel="icon" href="logo.jpg">
<style>
:root{{--red:#E1062C;--mut:#a9a9b6;--green:#00C853;--card:#121217;--line:#26262f}}
*{{box-sizing:border-box}}
body{{margin:0;color:#fff;background:#08080a;font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
.wrap{{max-width:820px;margin:0 auto;padding:16px 14px 28px}}
header{{display:flex;align-items:center;gap:12px;margin-bottom:14px}}
.logo{{width:52px;height:52px;border-radius:50%;border:2px solid var(--red);flex:none}}
h1{{font-size:20px;line-height:1.2;margin:0;font-weight:800}}h1 span{{color:#ff3355}}
.sub{{color:var(--mut);font-size:12px;margin-top:2px}}
.bar{{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 10px}}
h2{{font-size:15px;margin:0;font-weight:700}}h2 span{{color:var(--green);font-weight:600;font-size:13px;margin-left:6px}}
.redeem{{background:var(--red);color:#fff;text-decoration:none;font-weight:700;padding:10px 14px;border-radius:9px;font-size:13px;white-space:nowrap}}
.grid{{display:grid;grid-template-columns:1fr;gap:8px}}
.code{{display:flex;align-items:center;gap:12px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--green);border-radius:10px;padding:10px 12px}}
.dead{{border-left-color:var(--red)}}
.txt{{flex:1;min-width:0}}
.name{{font-size:16px;font-weight:800;letter-spacing:.4px;overflow-wrap:anywhere}}
.dead .name{{color:var(--mut);text-decoration:line-through}}
.reward{{font-size:13px;color:#dcdce4}}.date{{font-size:12px;color:var(--mut)}}.dead .reward{{color:var(--mut)}}
button{{min-width:76px;min-height:40px;border:0;border-radius:9px;background:var(--green);color:#002b12;font-family:inherit;font-size:14px;font-weight:700;cursor:pointer}}
.tag{{color:#ff7b90;font-size:12px;font-weight:600}}
.how{{color:var(--mut);font-size:13px;margin:12px 0 22px}}.how b{{color:#fff}}
.links{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}}
.link{{display:flex;align-items:center;gap:9px;min-height:50px;padding:8px 10px;border-radius:10px;background:var(--card);border:1px solid var(--line);color:#fff;text-decoration:none;min-width:0}}
.link b{{display:block;font-size:13px;line-height:1.25}}.link small{{color:var(--mut);font-size:12px}}
.ic{{width:30px;height:30px;border-radius:8px;display:grid;place-items:center;font-size:15px;flex:none}}
a:hover,button:hover{{filter:brightness(1.15)}}:focus-visible{{outline:2px solid #fff;outline-offset:2px}}
.none{{color:var(--mut)}}footer{{color:#8a8a99;font-size:12px;margin-top:20px}}
@media(min-width:640px){{.wrap{{padding-top:28px}}.grid{{grid-template-columns:1fr 1fr}}.links{{grid-template-columns:repeat(3,1fr)}}}}
</style></head><body><div class="wrap">
<header><img class="logo" src="logo.jpg" alt="FMM logo"><div><h1>FC MOBILE <span>CODES</span></h1>
<div class="sub">FC Mobile Mania (FMM) · updated {e(updated)} BD time</div></div></header>
<div class="bar"><h2>Redeem codes<span>{live} live</span></h2><a class="redeem" href="{REDEEM}" target="_blank" rel="noopener">Redeem on EA ➜</a></div>
<div class="grid">{cards}
</div>
<p class="how"><b>How to redeem:</b> copy a code, open redeem.fcm.ea.com, log in with your EA account, paste the code, then collect the reward from your FC Mobile inbox.</p>
<h2>Follow FMM</h2>
<div class="links">{links}
</div>
<footer>Not affiliated with EA. Codes are checked every hour.</footer>
</div>
<script>function cp(b,c){{navigator.clipboard&&navigator.clipboard.writeText(c);b.textContent='Copied ✓';setTimeout(()=>b.textContent='Copy',1500)}}</script>
</body></html>"""
