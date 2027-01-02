"""FMM "Players and Cards" page: new cards, cheap cards, best per position, Top 10, card of the day, compare, reviews.

Data and review engine come from the fmm-automation repo (FMM_DIR), which the FMM cloud keeps fresh.
"""
import datetime as dt, html, json, os, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FMM = Path(os.environ.get("FMM_DIR", HERE / "_fmm"))
sys.path.insert(0, str(FMM))
from codespage import head, foot  # noqa: E402

POS = ["ST", "LW", "RW", "CAM", "CM", "CDM", "LM", "RM", "LB", "CB", "RB", "GK"]
FACE = ["PAC", "SHO", "PAS", "DRI", "DEF", "PHY"]
GK = [("DIV", "gkd"), ("HAN", "gkh"), ("KIC", "gkk"), ("REF", "ref"), ("POS", "gkp")]
WEEKLY = [("PAC", "fastest cards"), ("SHO", "best shooters"), ("DRI", "best dribblers"), ("PAS", "best passers"),
          ("PHY", "strongest cards"), ("DEF", "best defenders")]
CHEAP = 5000
e = html.escape


def load(name):
    return json.loads((FMM / "content" / name).read_text(encoding="utf-8"))


def key(n, o, p):
    return unicodedata.normalize("NFKD", n or "").encode("ascii", "ignore").decode().lower().strip(), o, p


def stats(c):
    return [(l, c["stats"].get(k, 0)) for l, k in GK] if c["pos"] == "GK" else [(f, c["face"][f]) for f in FACE]


def data():
    """Released cards only (events the FMM cloud has confirmed), one per name + OVR + position."""
    from fmm import review
    st, seen = load("featured.json"), load("trends.json").get("programs_seen", [])
    hold = set(st.get("hold_programs", []))
    known = set(st.get("confirmed_programs", []))
    from fmm.trends import program_confirmed
    ok = lambda p: bool(p) and p not in hold and (p in known or program_confirmed(p, seen))
    prices = {key(c["player_name"], c["ovr"], c["position"]): c for c in load("shard_prices.json")["cards"] if c.get("shard_value")}
    db = {key(p["name"], p["ovr"], p["pos"]): p for p in load("players_db.json")["players"].values()}
    cards = {}
    for c in load("card_stats.json")["cards"]:
        k = key(c["name"], c["ovr"], c["pos"])
        if not c["name"] or k in cards or not ok(c["program"]):
            continue
        extra = db.get(k, {})
        cards[k] = {**c, "added": extra.get("added") or "", "shards": (prices.get(k) or {}).get("shard_value") or 0,
                    "rank": review.key_avg(c, review.group(c["pos"])),
                    **{f: extra[f] for f in ("weak_foot", "skill_moves") if extra.get(f)}}
    return sorted(cards.values(), key=lambda c: (-c["ovr"], -c["rank"])), prices


def one_per_player(cards, n):
    out, seen = [], set()
    for c in cards:
        if c["name"] not in seen:
            seen.add(c["name"]); out.append(c)
        if len(out) == n:
            break
    return out


def thumbs(cards):
    """Small local card pictures (kept between runs); a picture that fails is left out and tried again next run."""
    from fmm import fmf
    folder = HERE / "cards"
    folder.mkdir(exist_ok=True)

    def make(c):
        f = folder / f"{c['id']}.webp"
        try:
            if not f.exists():
                fmf.build_card({**c, "layout": {}, "colors": {}}, 256).resize((176, 176)).save(f, quality=82)
            c["img"] = f"cards/{f.name}"
        except Exception as ex:
            print("no picture:", c["name"], type(ex).__name__)
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(make, {c["id"]: c for c in cards}.values()))
    keep = {c["id"] for c in cards}
    for f in folder.glob("*.webp"):
        if f.stem not in keep:
            f.unlink()


def tile(c, note):
    pic = f'<img src="{c["img"]}" alt="{c["ovr"]} {e(c["name"])} {c["pos"]} card" width="88" height="88" loading="lazy">' if c.get("img") else f'<div class="noimg">{c["ovr"]}</div>'
    return f'<div class="tile">{pic}<b>{e(c["name"])}</b><small>{note}</small></div>'


def page(now):
    from fmm import review
    cards, prices = data()
    new = one_per_player(sorted((c for c in cards if c["added"]), key=lambda c: c["added"], reverse=True), 12)
    # cheap list also holds cards under 120 OVR's stat list, so it only needs price + picture
    cheap = one_per_player(sorted((c for c in cards if 0 < c["shards"] < CHEAP), key=lambda c: (-c["ovr"], c["shards"])), 12)
    best = {p: one_per_player([c for c in cards if c["pos"] == p], 6) for p in POS}
    week = now.isocalendar()[1]
    stat, title = WEEKLY[week % len(WEEKLY)]
    top = one_per_player(sorted((c for c in cards if c["pos"] != "GK"), key=lambda c: (-c["face"][stat], -c["ovr"])), 10)
    pool = one_per_player(cards, 60)
    day = pool[now.toordinal() * 7 % len(pool)]
    from morepages import pool as best_pool
    games = best_pool(cards)
    # hidden gem = better key stats than the average card ONE OVR higher in the same position
    avg = lambda p, o: (lambda r: sum(r) / len(r) if r else 1e9)([x["rank"] for x in cards if x["pos"] == p and x["ovr"] == o])
    gems = one_per_player(sorted((c for c in cards if c["ovr"] <= cards[0]["ovr"] - 2 and c["rank"] > avg(c["pos"], c["ovr"] + 1)),
                                 key=lambda c: avg(c["pos"], c["ovr"] + 1) - c["rank"]), 6)
    shown = games + gems + new + cheap + [c for b in best.values() for c in b] + top + [day]
    thumbs(shown)
    pics = {c["id"]: c.get("img") for c in shown}
    for c in shown:
        c["img"] = pics.get(c["id"])

    def rev(c, full=False):
        r = review.review(c, [x for x in cards if x["ovr"] >= 120])
        line = lambda t, xs: f'<p><i>{t}</i> {e(", ".join(xs))}</p>'
        pic = f'<img src="{c["img"]}" alt="" width="88" height="88" loading="lazy">' if c.get("img") else ""
        nums = "".join(f"<span>{l} <b>{v}</b></span>" for l, v in stats(c))
        return f"""<div class="rev">{pic}<div><div class="rt"><b>{c["ovr"]} {e(c["name"])} {c["pos"]}</b><em>{r["score"]}/10</em></div>
{f'<div class="nums">{nums}</div>' if full else ''}{line("Good:", r["short_pros"])}{line("Weak:", r["short_cons"])}</div></div>"""

    tiles = lambda xs, note: f'<div class="tiles">{"".join(tile(c, note(c)) for c in xs)}</div>'
    pages = "".join(f'<div class="pos" id="p-{p}"{"" if p == "ST" else " hidden"}>{tiles(best[p], lambda c: str(c["ovr"]) + " OVR")}</div>' for p in POS)
    chips = "".join(f'<button class="chip" aria-pressed="{"true" if p == "ST" else "false"}" onclick="pos(this,\'{p}\')">{p}</button>' for p in POS)
    rows = "".join(f'<li><span>{e(c["name"])} <small>{c["ovr"]} {c["pos"]}</small></span><b>{c["face"][stat]}</b></li>' for c in top)
    (HERE / "cards.json").write_text(json.dumps(
        [[f'{key(c["name"], 0, 0)[0].title()} {c["ovr"]} {c["pos"]}', c["name"], c["pos"] == "GK", [v for _, v in stats(c)], c["shards"], c["pos"], c["ovr"], c["id"] if c.get("img") else ""] for c in cards],
        ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    checked = dt.datetime.fromisoformat(load("shard_prices.json")["saved"]).strftime("%d %b")
    import morepages
    for name, make in (("play.html", morepages.play), ("guide.html", morepages.guide)):
        (HERE / name).write_text(make(now, cards), encoding="utf-8", newline="\n")
    return head("FC Mobile Players and Cards: New, Cheap and Best Cards | FMM",
                "New FC Mobile cards, cheap Star Shard cards, the best cards for every position, card compare and FMM reviews.",
                "cards.html", "PLAYERS", "& CARDS") + f"""
<h2>Card of the day</h2>{rev(day, True)}
<h2>New cards</h2>{tiles(new, lambda c: f'{c["ovr"]} {c["pos"]}')}
<h2>Best cheap cards <small>under {CHEAP:,} Star Shards, prices from {checked}</small></h2>{tiles(cheap, lambda c: f'{c["ovr"]} {c["pos"]}<b class="sh">{c["shards"]:,}</b>')}
<h2>Hidden gems <small>better key stats than most cards one OVR higher</small></h2>{tiles(gems, lambda c: f'{c["ovr"]} {c["pos"]}' + (f'<b class="sh">{c["shards"]:,}</b>' if c["shards"] else ""))}
<h2>Best cards by position</h2><div class="chips">{chips}</div>{pages}
<h2>Top 10 this week: {title}</h2><ol class="top">{rows}</ol>
<h2>Compare two cards</h2>
<div class="cmp"><input id="a" list="dl" placeholder="First card, e.g. Messi" aria-label="First card" onfocus="cards()" oninput="cmp()">
<input id="b" list="dl" placeholder="Second card" aria-label="Second card" onfocus="cards()" oninput="cmp()"></div><datalist id="dl"></datalist><div id="out" aria-live="polite"></div>
<h2>FMM reviews <small>scores from the in-game stats</small></h2><div class="revs">{"".join(rev(c) for c in new[:6])}</div>
<p class="how">Video reviews: <a href="https://www.youtube.com/shorts/3xvXDi5sJ0A" target="_blank" rel="noopener">124 Vidić</a> · <a href="https://www.youtube.com/shorts/AdEsb6PBdMk" target="_blank" rel="noopener">124 Cafu</a></p>
<script>
function pos(b,p){{document.querySelectorAll('.pos').forEach(x=>x.hidden=x.id!='p-'+p);document.querySelectorAll('.chip').forEach(x=>x.setAttribute('aria-pressed',x==b))}}
let D,$=i=>document.getElementById(i);
async function cards(){{if(D)return;D=[];try{{D=await(await fetch('cards.json')).json()}}catch(x){{D=null;return}}
D.forEach(c=>{{const o=document.createElement('option');o.value=c[0];$('dl').append(o)}});cmp()}}
function cmp(){{const f=i=>{{const v=$(i).value.trim().toLowerCase();return v&&D?D.find(c=>c[0].toLowerCase()==v):null}},a=f('a'),b=f('b'),o=$('out');o.textContent='';if(!a||!b)return;
const row=(l,x,y,w)=>{{const r=document.createElement('div');r.className='cr';[x,l,y].forEach((t,i)=>{{const s=document.createElement('span');s.textContent=t;if(i!=1&&w==(i?2:1))s.className='win';r.append(s)}});o.append(r)}};
row('',a[0],b[0]);if(a[2]!=b[2]){{row('Goalkeepers only compare with goalkeepers','','');return}}
const L=a[2]?{json.dumps([g[0] for g in GK])}:{json.dumps(FACE)};let s=[0,0];L.forEach((l,i)=>{{const x=a[3][i],y=b[3][i],w=x>y?1:y>x?2:0;if(w)s[w-1]++;row(l,x,y,w)}});
if(a[4]||b[4])row('Star Shards',a[4]?a[4].toLocaleString('en'):'-',b[4]?b[4].toLocaleString('en'):'-');row('Stats won',s[0],s[1],s[0]>s[1]?1:s[1]>s[0]?2:0)}}
</script>""" + foot()
