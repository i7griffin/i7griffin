"""Rebuilds README.md and assets/ from live GitHub data."""
import base64, json, os, urllib.request
from html import escape
USER = "i7griffin"
COL = ["#33e0f0", "#ff4d7d", "#2fbf71", "#f2a900", "#a371f7", "#33c9d6"]
THEMES = {"dark": ("#070b12", "#d3e2f0", "#7b8ea6"), "light": ("#f4f8fc", "#0d1420", "#4a5b72")}
# Used only when a repo has no description on GitHub
ABOUT = {"Isolation-container": "A minimal Linux container built from scratch",
         "Multi-Client-Chat-Server-": "Threaded and epoll chat servers over TCP",
         "CryptoLab": "Classical and modern ciphers written by hand"}

def api(path, body=None):
    head = {"User-Agent": USER}
    if os.getenv("GITHUB_TOKEN"): head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request("https://api.github.com" + path, json.dumps(body).encode() if body else None, head)
    return json.load(urllib.request.urlopen(req))

def font(name, file):
    data = base64.b64encode(open(f"fonts/{file}.woff2", "rb").read()).decode()
    return f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{data})}}"

def text(x, y, s, size, fill, family="M", extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{fill}' font-family='{family},monospace' {extra}>{escape(str(s))}</text>"

def cut(s, n): return s if len(s) <= n else s[:n - 1].rstrip() + "…"

def skyline(name, w, h):
    if name.startswith("city"): return ""
    fill, out = ("#14233a" if name.endswith("dark") else "#d5e2f1"), ""
    for i, x in enumerate(range(6, w - 40, 46)):
        t = min(h * .7, 30 + (i * 37) % 90)
        out += f"<rect x='{x}' y='{h - t:.0f}' width='40' height='{t:.0f}' fill='{fill}' opacity='.6'/>"
        for k in range(int(t // 24)):
            if (i + k) % 3 == 0:
                out += f"<rect x='{x + 8 + (k % 2) * 16}' y='{h - t + 8 + k * 22:.0f}' width='5' height='7' fill='{COL[(i + k) % 4]}' opacity='.45'/>"
    return out

def save(name, w, h, body, bg):
    css = font("H", "head") + font("M", "mono")
    open(f"assets/{name}.svg", "w").write(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'><style>{css}</style><rect width='{w}' height='{h}' rx='14' fill='{bg}'/><defs><pattern id='g' width='48' height='48' patternUnits='userSpaceOnUse'><path d='M48 0H0V48' fill='none' stroke='#7b8ea6' stroke-opacity='.14'/></pattern></defs><rect width='{w}' height='{h}' rx='14' fill='url(#g)' stroke='#33e0f0' stroke-opacity='.35'/>{skyline(name, w, h)}{body}</svg>")

def train(path, dur, ink, color):
    return f"<circle r='7' fill='{ink}' stroke='{color}' stroke-width='3'><animateMotion dur='{dur}s' repeatCount='indefinite' path='{path}'/></circle>"

def city(ink, mute, night):
    """Skyline with an elevated train: the header image."""
    s = "<circle cx='790' cy='70' r='30' fill='%s'/>" % ("#d3e2f0" if night else "#f2a900")
    x = 0
    for i, h in enumerate([90,140,70,175,115,80,155,100,190,75,130,95,165,85,120]):
        s += f"<rect x='{x+4}' y='{300-h}' width='52' height='{h}' fill='{'#111b2b' if night else '#c3d2e4'}'/>"
        for row in range((h - 20) // 22):
            for col in range(3):
                if (i * 7 + row * 3 + col * 5) % 4 == 0:
                    lamp = ["#33e0f0", "#ff4d7d", "#f2a900"][(i + row) % 3]
                    blink = f"<animate attributeName='opacity' values='1;.2;1' dur='{3+(i+col)%4}s' repeatCount='indefinite'/>" if (row + col) % 3 == 0 else ""
                    s += f"<rect x='{x+12+col*14}' y='{312-h+row*22}' width='7' height='10' fill='{lamp}'>{blink}</rect>"
        x += 60
    s += "<path d='M0 300H900' stroke='#33e0f0' stroke-width='5'/>" + "".join(f"<path d='M{p} 302V330' stroke='{mute}' stroke-width='6'/>" for p in range(40, 900, 120))
    car = "".join(f"<rect x='{k*86}' y='268' width='80' height='28' rx='8' fill='#ff4d7d'/>" + "".join(f"<rect x='{k*86+9+j*17}' y='274' width='11' height='11' rx='2' fill='#fff'/>" for j in range(4)) for k in range(3))
    s += f"<g>{car}<animateTransform attributeName='transform' type='translate' from='-270 0' to='900 0' dur='9s' repeatCount='indefinite'/></g>"
    s += text(36, 62, "Maria Griffin Raj", 42, ink, "H") + text(36, 90, "griffin@sec:~$ cybersecurity, Linux, networking, cryptography", 14, "#33e0f0" if night else "#0b6f80")
    return s

def build(repos, weeks):
    repos = sorted((r for r in repos if not r["fork"] and r["name"].lower() != USER), key=lambda r: r["pushed_at"], reverse=True)
    langs = {}
    for r in repos: langs.setdefault(r["language"] or "Notes", []).append(r)
    lines = sorted(langs.items(), key=lambda kv: -len(kv[1]))[:6]
    color = {l: COL[i] for i, (l, _) in enumerate(lines)}
    for mode, (bg, ink, mute) in THEMES.items():
        # metro map: one line per language, one station per repo (4 newest)
        save(f"city-{mode}", 900, 330, city(ink, mute, mode == "dark"), bg)
        h = 100 + 75 * len(lines)
        s = text(36, 48, "Network map", 24, ink, "H")
        for i, (lang, rs) in enumerate(lines):
            y, c = 110 + 75 * i, COL[i]
            d = f"M170 {y}H860"
            s += f"<path d='{d}' stroke='{c}' stroke-width='8' stroke-linecap='round'/>" + text(36, y + 5, cut(lang, 12), 15, c, "H")
            for j, r in enumerate(rs[:4]):
                x = 250 + 175 * j
                s += f"<circle cx='{x}' cy='{y}' r='9' fill='{bg}' stroke='{ink}' stroke-width='3'/>" + text(x, y - 18, cut(r["name"].strip("-"), 20), 12, ink, extra="text-anchor='middle'")
            s += train(d, 8 + i * 2, ink, c)
        save(f"map-{mode}", 900, h, s, bg)
        # project cards
        for n, r in enumerate(repos[:6]):
            c = color.get(r["language"] or "Notes", COL[5])
            words, rows = (r["description"] or ABOUT.get(r["name"]) or "Project notes and code").split(), [""]
            for w in words:
                if rows[-1] and len(rows[-1] + w) > 42: rows.append("")
                rows[-1] += w + " "
            s = f"<path d='M22 22V134' stroke='{c}' stroke-width='8' stroke-linecap='round'/>" + train("M22 22V134V22", 5, ink, c)
            s += text(46, 40, cut(r["name"].strip("-"), 26), 21, ink, "H")
            s += "".join(text(46, 72 + 20 * k, cut(row.strip(), 44), 13, mute) for k, row in enumerate(rows[:2]))
            s += text(46, 130, f"{r['language'] or 'Notes'} | updated {r['pushed_at'][:10]}", 12, c)
            save(f"card{n}-{mode}", 440, 156, s, bg)
        # contribution line: one stop per week
        top = max(weeks) or 1
        pts = [(40 + i * 820 / max(len(weeks) - 1, 1), 145 - 80 * v / top) for i, v in enumerate(weeks)]
        d = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        s = text(36, 38, f"{sum(weeks)} contributions in {len(weeks)} weeks", 20, ink, "H")
        s += f"<path d='{d}' fill='none' stroke='{COL[2]}' stroke-width='5' stroke-linejoin='round'/>"
        s += "".join(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='4' fill='{bg}' stroke='{ink}' stroke-width='2'/>" for x, y in pts) + train(d, 12, ink, COL[2])
        save(f"log-{mode}", 900, 170, s, bg)

    def pic(n, alt, w="100%"):
        return f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/{n}-light.svg"><img src="./assets/{n}-dark.svg" width="{w}" alt="{escape(alt)}"></picture>'
    cards = "\n".join(f'<a href="{r["html_url"]}">{pic(f"card{n}", r["name"], "49%")}</a>' for n, r in enumerate(repos[:6]))
    signs = []
    for i, (lang, rs) in enumerate(langs.items()):
        c = color.get(lang, COL[5])
        signs.append(f"### {lang} line")
        for j, r in enumerate(rs):
            key = f"stop{i}_{j}"
            for mode, (bg, ink, mute) in THEMES.items():
                body = f"<path d='M40 0V90' stroke='{c}' stroke-width='10'/><circle cx='40' cy='45' r='13' fill='{bg}' stroke='{ink}' stroke-width='5'/>"
                body += text(76, 40, cut(r["name"].strip("-"), 40), 21, ink, "H")
                body += text(76, 66, cut(r["description"] or ABOUT.get(r["name"]) or "Project notes and code", 85), 13, mute)
                body += f"<rect x='775' y='29' width='95' height='32' rx='16' fill='{c}'/>" + text(822, 50, "Board", 15, "#070b12", "H", "text-anchor='middle'")
                save(f"{key}-{mode}", 900, 90, body, bg)
            signs.append(f'<a href="{r["html_url"]}">{pic(key, r["name"])}</a>')
    stops = "\n\n".join(signs)
    def button(label, url, col):
        return f'<a href="{url}"><img src="https://img.shields.io/badge/{label}-{col}?style=for-the-badge&labelColor=070b12" alt="{label}"></a>'
    nav = " ".join([button("Portfolio", "https://i7griffin.github.io/", "33e0f0"),
        button("LinkedIn", "https://www.linkedin.com/in/maria-griffin-raj-i-4ab969330/", "ff4d7d"),
        button("Bandit_writeup", f"https://github.com/{USER}/overthewire-bandit-writeup", "2fbf71"),
        button("Say_hello", f"https://github.com/{USER}/{USER}/issues/new?title=Hello+Griffin", "f2a900")])
    open("README.md", "w").write(f"""{pic("city", "Maria Griffin Raj: a night city with a passing metro train")}

{pic("map", "Metro map of my repositories by language")}

<p align="center">{nav}</p>

B.Tech CSE (Cybersecurity) at Shiv Nadar University Chennai, class of 2029. I hold the Google Cybersecurity Professional Certificate and practise on OverTheWire, TryHackMe and PortSwigger.

## Latest stations

{cards}

## Choose your line

Pick a station and board.

{stops}

<details>
<summary><b>griffin@sec:~$ whoami</b></summary>

```text
name    : Maria Griffin Raj
study   : B.Tech CSE (Cybersecurity), Shiv Nadar University Chennai
cert    : Google Cybersecurity Professional Certificate
into    : Linux, networking, cryptography
tools   : Python, C, C++, Bash, SQL, Wireshark, Nmap
```

</details>

## Service log

{pic("log", "Weekly contributions")}

<sub>{len(repos)} public projects. Rebuilt daily from GitHub data.</sub>
""")

if __name__ == "__main__":
    query = '{user(login:"%s"){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount}}}}}}' % USER
    cal = api("/graphql", {"query": query})["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]][-26:]
    build(api(f"/users/{USER}/repos?per_page=100"), weeks)
