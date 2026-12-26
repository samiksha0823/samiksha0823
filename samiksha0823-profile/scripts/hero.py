"""Draws assets/hero.svg: your code-character portrait + your live contribution calendar."""
import datetime as dt, html, pathlib, re, sys, urllib.request

USER = "samiksha0823"
ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
TOP, INK = "#c9b8ff", "#17132b"
LEVELS = ["#2a2545", "#4b3f80", "#705dbb", "#9b86e8", "#c9b8ff"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "readme-hero"})
    return urllib.request.urlopen(req, timeout=30).read()


def calendar():
    page = get(f"https://github.com/users/{USER}/contributions").decode()
    cells = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        cells[a["id"]] = (dt.date.fromisoformat(a["data-date"]), int(a["data-level"]))
    days = []
    for target, tip in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', page):
        if target in cells:
            n = re.match(r"\s*([\d,]+) contribution", tip)
            day, level = cells[target]
            days.append((day, int(n[1].replace(",", "")) if n else 0, level))
    if len(days) < 360:
        sys.exit("Unexpected calendar data; keeping the old image.")
    return sorted(days)


def portrait():
    """The ready-made character portrait; your photo itself is not in the repo."""
    art = (ASSETS / "portrait.txt").read_text(encoding="utf-8")
    return f'<g transform="translate(680 0)" font-family="monospace" font-size="6.6" font-weight="bold" fill="{INK}">{art}</g>'


def text(s, x, y, size, fill=INK, font="Arial, Helvetica, sans-serif"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-family="{font}">{html.escape(s)}</text>'


def render(days):
    total = sum(n for _, n, _ in days)
    active = sum(1 for _, n, _ in days if n)
    best = run = 0
    for _, n, _ in days:
        run = run + 1 if n else 0
        best = max(best, run)
    first = days[0][0] - dt.timedelta(days=(days[0][0].weekday() + 1) % 7)
    grid, last, last_x = [], None, -99
    for day, _, level in days:
        col, row = divmod((day - first).days, 7)
        x = 42 + col * 21.1
        grid.append(f'<rect x="{x:.1f}" y="{620 + row * 21.1:.1f}" width="17" height="17" rx="4" fill="{LEVELS[level]}"/>')
        if row == 0 and day.month != last:
            if x - last_x > 45 and col < 52:
                grid.append(text(day.strftime("%b"), round(x), 604, 15, "#a49fc0"))
                last_x = x
            last = day.month
    serif = "Georgia, 'Times New Roman', serif"
    peak = max(n for _, n, _ in days)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 828">
<clipPath id="c"><rect width="1200" height="828" rx="28"/></clipPath><g clip-path="url(#c)">
<rect width="1200" height="560" fill="{TOP}"/>{portrait()}
<rect y="560" width="1200" height="268" fill="{INK}"/>
{text("Samiksha Bhardwaj, AI/ML student researcher", 42, 66, 25)}
{text(f"{total:,}", 34, 390, 250, font=serif)}
{text("contributions in the last year", 42, 486, 46, font=serif)}
{"".join(grid)}
{text(f"{active} active days   /   {best}-day longest streak   /   {peak} on the busiest day", 42, 800, 19, "#e6e2f7")}
</g></svg>'''


PROJECTS = {
    "topovendor": ("TopoVendorAI", "persistent homology × vendor risk", "#c9b8ff"),
    "topograph": ("TopoGraph", "topology of knowledge graphs", "#ffc9a8"),
    "eco": ("Eco-Topology", "canopy voids from LiDAR", "#bfe8c2"),
    "bio": ("Bioinformatics", "sequences, alignments, trees", "#aedcf5"),
}


def cards():
    for slug, (name, sub, color) in PROJECTS.items():
        (ASSETS / f"{slug}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 280">'
            f'<rect width="600" height="280" rx="24" fill="{color}"/>'
            f'{text(name, 36, 160, 58, font="Georgia, serif")}{text(sub, 38, 220, 26)}</svg>', encoding="utf-8")


if __name__ == "__main__":
    cards()
    (ASSETS / "hero.svg").write_text(render(calendar()), encoding="utf-8")
