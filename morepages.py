"""FMM "Play" page (calculator, squad builder, pack simulator, games) and "Guide" page (formations, timers, TOTY, tips)."""
import ast, datetime as dt, html, json, re
from codespage import head, foot
from cardspage import FMM, HERE, load, one_per_player, tile

e = html.escape
# 124s etc. from the owner's own recordings (docs/CHANGELOG.md in the FMM repo): event, drafts, 123+ cards he got, best pull
DRAFTS = [("Winter Wonders, Draft F", 190, 1, "Theo Hernández 124, in the last pack"),
          ("Winter Wonders, Draft E", 230, 1, "De Jong 123, and 4 times Rémy 122"),
          ("Winter Wonders, Draft C", 130, 1, "Shearer 123, in the last pack"),
          ("Winter Wonders, Draft D", 110, 2, "Baines 123, twice"),
          ("Winter Sale Special, Draft B", 140, 2, "Shevchenko 123 and Lampard 123"),
          ("Stellar Capricorn", 70, 1, "José Sá 123, in the last pack"),
          ("Winter Sale Special, Draft A", 39, 0, "Debast 122")]
EVENTS = [("TOTY vote closes", "2027-01-08T17:59:00Z")]  # only dates EA has published (ea.com, fcm27-toty-voting)


def literals(name):
    """Plain constants of fmm/formation.py, read without importing its video code."""
    out = {}
    for n in ast.parse((FMM / "fmm" / "formation.py").read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in name:
            out[n.targets[0].id] = ast.literal_eval(n.value)
    return [out[n] for n in name]


def pool(cards, n=240):
    """The best card of the best players: the ones with a picture for the games."""
    return one_per_player(cards, n)


def daily_pair(cards, now):
    """This or that: picked once a day and kept, so the two names never change while people vote."""
    f, day = HERE / "daily.json", now.date().isoformat()
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if d.get("day") != day:
        i, top = now.toordinal(), one_per_player([c for c in cards if c.get("img")], 90)
        a = top[i * 7 % len(top)]
        near = [c for c in top if c["pos"] == a["pos"] and c["name"] != a["name"]] or [c for c in top if c["name"] != a["name"]]
        b = near[i % len(near)]
        d = {"day": day, "cards": [[f'{c["ovr"]} {c["name"]}', c["pos"], c["img"]] for c in (a, b)]}
        f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def play(now, cards):
    d = daily_pair(cards, now)
    shapes, = literals(["SHAPE"]); back, = literals(["BACK4"])
    spots = {k: [[p, round(x * 100), round(y * 100)] for p, x, y in back + v] for k, v in shapes.items()}
    opts = "".join(f"<option>{k}</option>" for k in spots)
    duel = "".join(f'<button onclick="vote({i})"><img src="{c[2]}" alt="{e(c[0])} {c[1]}" width="120" height="120"><b>{e(c[0])}</b><small id="v{i}">{c[1]}</small></button>'
                   for i, c in enumerate(d["cards"]))
    return head("FC Mobile Squad Builder, Pack Simulator and Shard Calculator | FMM",
                "Free FC Mobile tools and games: squad builder with a share picture, pack simulator, Star Shard calculator, guess the player.",
                "play.html", "PLAY", "& TOOLS") + f"""
<h2>This or that <small>new every day</small></h2><div class="duel" data-day="{d['day']}">{duel}</div>
<h2>Guess the player</h2><div class="box guess"><img id="gi" alt="Hidden card" width="150" height="150"><div><p id="gt">Loading…</p><div id="go" class="opts"></div><p class="mut">Streak: <b id="gs">0</b> · Best: <b id="gb">0</b></p></div></div>
<h2>Pack simulator <small>just for fun: our own odds, not EA's</small></h2><div class="box"><button class="act" id="pk" onclick="pack()">Open a pack</button><div id="po" class="tiles"></div><p class="mut" id="pb"></p></div>
<h2>Star Shard calculator</h2><div class="box calc"><label>Card you want<input id="sc" list="dl" placeholder="e.g. Dalglish" onfocus="names()" oninput="calc()"></label>
<label>Shards you have<input id="sh" type="number" inputmode="numeric" min="0" oninput="calc()"></label><label>Shards you get a day<input id="sd" type="number" inputmode="numeric" min="0" oninput="calc()"></label><p id="so" class="full" aria-live="polite">Pick a card to see how long it takes.</p></div><datalist id="dl"></datalist>
<h2>Squad builder</h2><div class="box"><div class="cmp"><select id="fo" aria-label="Formation" onchange="draw()">{opts}</select><button class="act" onclick="pic(this)">Share picture</button></div>
<div class="find" id="fi" hidden><input id="fs" placeholder="Search a player" aria-label="Search a player" oninput="find()"><div id="fr"></div></div>
<canvas id="cv" width="1080" height="1350" role="img" aria-label="Your squad. Tap a position to choose a player."></canvas><p class="mut"><span id="ov">Tap a position to choose a player.</span> <button class="lnk" onclick="if(confirm('Empty the whole squad?')){{team={{}};keep()}}">Empty squad</button></p></div>
<script>const SPOTS={json.dumps(spots, separators=(",", ":"))};</script>""" + foot().replace("</body>", '<script src="play.js" defer></script></body>')


def pitch(spots):
    dots = "".join(f'<circle cx="{x * 100:.0f}" cy="{y * 120:.0f}" r="6.5" fill="#E1062C" stroke="#fff"/><text x="{x * 100:.0f}" y="{y * 120 + 1.8:.1f}" font-size="5" font-weight="700" fill="#fff" text-anchor="middle" font-family="sans-serif">{p}</text>' for p, x, y in spots)
    return f'<svg viewBox="0 0 100 120" aria-hidden="true"><rect width="100" height="120" rx="4" fill="#14602f"/><path d="M0 60h100M30 0v14h40V0M30 120v-14h40v14" stroke="#ffffff66" fill="none"/><circle cx="50" cy="60" r="11" stroke="#ffffff66" fill="none"/>{dots}</svg>'


def guide(now, cards):
    shapes, back, modes = literals(["SHAPE", "BACK4", "MODES"])
    names = {"H2H": "Head to Head", "VSA": "VS Attack", "MANAGER": "Manager Mode"}
    forms = "".join(f'<h3>{names[m]}</h3><div class="forms">' + "".join(
        f'<div class="form">{pitch(back + shapes[f])}<b>{i}. {e(f.title())}</b><small>{e(why)}</small></div>' for i, (f, why) in enumerate(modes[m][2], 1))
        + f'</div><p class="how">{e(modes[m][3])}</p>' for m in names)
    real = one_per_player([c for c in cards if "TOTY27" in (c.get("program") or "")], 12)
    if real:
        toty = "<h2>TOTY 27 cards</h2><div class=\"tiles\">" + "".join(tile(c, f'{c["ovr"]} {c["pos"]}') for c in real) + "</div>"
    else:
        pics = sorted((HERE / "toty").glob("*.webp"))
        label = lambda f: re.sub(r"(?<=[a-z])(?=[A-Z])", " ", f.stem.split("_")[0])
        toty = ('<h2>TOTY 27 concepts <small>made by FMM, not real cards. EA has not given a release date</small></h2><div class="tiles row">'
                + "".join(f'<div class="tile"><img src="toty/{f.name}" alt="{e(label(f))} TOTY 27 concept card" width="88" height="88" loading="lazy"><b>{e(label(f))}</b><small>{f.stem.split("_")[1]}</small></div>' for f in pics) + "</div>")
    total, hits = sum(d[1] for d in DRAFTS), sum(d[2] for d in DRAFTS)
    rows = "".join(f"<tr><td>{e(n)}</td><td>{k}</td><td>{h}</td><td>{e(b)}</td></tr>" for n, k, h, b in DRAFTS)
    ev = "".join(f'<div class="timer" data-until="{u}"><small>{e(n)}</small><b>…</b></div>' for n, u in EVENTS if dt.datetime.fromisoformat(u.replace("Z", "+00:00")) > now)
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    begin = li(["<b>Link your EA account first.</b> It keeps your team safe, and codes only work with it.",
                '<b>Use every code.</b> The live ones are on <a href="./">our codes page</a>.',
                "<b>Log in every day,</b> even for one minute. Daily rewards add up.",
                "<b>Upgrade your 11 starters first.</b> Cards on the bench do not help you win.",
                "<b>Start with attackers</b> if you play VS Attack. You only attack there.",
                "<b>Choose one formation</b> and buy players for those positions, not random good cards.",
                '<b>Compare before you buy.</b> Two cards with the same OVR can have very different stats: <a href="cards.html">compare them here</a>.'])
    save = li(["<b>Have one goal.</b> Pick the card you want and put its price in <a href=\"play.html\">the shard calculator</a>.",
               "<b>Don't spend on the first day of an event.</b> Look at all the cards first.",
               f"<b>Drafts are not a plan.</b> We opened {total} and got {hits} cards of 123 or higher.",
               "<b>Check the guarantee</b> before you start a draft. If you can't reach it, save.",
               "<b>Look at cheap cards too.</b> Some under 5,000 shards are strong enough for a long time.",
               "<b>TOTY comes in January.</b> Save now if you want one of those cards."])
    return head("FC Mobile Guide: Best Formations, Daily Reset, TOTY 27 | FMM",
                "Best FC Mobile formations for Head to Head, VS Attack and Manager Mode, daily reset timer, TOTY 27, draft results and beginner tips.",
                "guide.html", "FC MOBILE", "GUIDE") + f"""
<div class="timers"><div class="timer" id="reset"><small>Daily reset in <span id="rl"></span></small><b>…</b></div>{ev}</div>
<h2>Best formations</h2>{forms}
{toty}
<h2>Our real draft results</h2><div class="scroll"><table><tr><th>Draft</th><th>Opened</th><th>123+</th><th>Best pull</th></tr>{rows}<tr class="sum"><td>Total</td><td>{total}</td><td>{hits}</td><td>about 1 in {round(total / hits)}</td></tr></table></div>
<p class="how">Counted from our own recordings. Your luck can be better or worse, and some of these came from a guarantee.</p>
<h2>Tips</h2><details><summary>New player? Start here</summary>{begin}</details><details><summary>How to save shards</summary>{save}</details>""" + foot()
