# Makes build/manual/manual.html from docs/manual/manual.html: the running
# footers (a named page for each chapter), each chapter's "In This Chapter"
# list, the contents and the index. The page numbers come from PAGES (a JSON
# file make_manual.sh writes from the PDF printed before); without it, "00".
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "docs", "manual", "manual.html")
OUT = os.path.join(ROOT, "build", "manual", "manual.html")
DOCS = os.path.join(ROOT, "docs")

# index entries: (entry, words to look for on the pages)
INDEX = [
    ("About GSLauncher", ["About GSLauncher"]),
    ("Add App", ["Add App"]),
    ("Add Selected", ["Add Selected"]),
    ("Apple key", ["Apple key", "Apple-key"]),
    ("applications", ["application"]),
    ("arrow keys", ["arrow key"]),
    ("boot disk", ["startup disk", "boot disk"]),
    ("build date", ["Built"]),
    ("Change Slot", ["Change Slot"]),
    ("check boxes", ["check box"]),
    ("Control Panels", ["Control Panels"]),
    ("date of the file", ["date of the file", "Show File Date"]),
    ("disks, scanning", ["Scan"]),
    ("Edit Slots", ["Edit Slots"]),
    ("Escape key", ["Escape"]),
    ("Find Apps", ["Find Apps"]),
    ("Finder, the", ["Finder"]),
    ("frame", ["frame"]),
    ("Help menu", ["Help menu"]),
    ("icons", ["icon"]),
    ("Icons folder", ["Icons folder", "<i>Icons</i> folder"]),
    ("installing", ["hard disk"]),
    ("keys 1 to 9", ["number key"]),
    ("last used", ["Last Used", "last started"]),
    ("launch count", ["Launch Count", "how many times"]),
    ("Launcher.Slots", ["Launcher.Slots"]),
    ("menus", ["menu"]),
    ("missing programs", ["not found"]),
    ("mouse", ["click"]),
    ("Move Left, Move Right", ["Move Left", "Move Right"]),
    ("Move Slot to Next Page", ["Move Slot to Next Page"]),
    ("names of slots", ["Rename Slot"]),
    ("New Page", ["New Page"]),
    ("Next Page", ["Next Page"]),
    ("pages", ["page of slots", "pages of slots", "New Page", "tabs"]),
    ("paths", ["path"]),
    ("ProDOS 8 programs", ["ProDOS 8"]),
    ("Quit to Finder", ["Quit to Finder"]),
    ("Remove Missing Slots", ["Remove Missing Slots"]),
    ("Remove Page", ["Remove Page"]),
    ("Remove Slot", ["Remove Slot"]),
    ("Rename Page", ["Rename Page"]),
    ("Rename Slot", ["Rename Slot"]),
    ("Restart", ["Restart"]),
    ("scroll bar", ["scroll bar"]),
    ("Set Start", ["Set Start"]),
    ("Shut Down", ["Shut Down"]),
    ("slots", ["slot"]),
    ("slots file", ["slots file", "Launcher.Slots"]),
    ("star in a path", ["star"]),
    ("starting GSLauncher", ["Double-click the GSLauncher"]),
    ("starting programs", ["Click a slot", "click a slot", "click its slot"]),
    ("starting with the computer", ["Set Start"]),
    ("system requirements", ["System 6"]),
    ("Tab key", ["Tab"]),
    ("tabs", ["tab"]),
    ("View menu", ["View menu"]),
    ("volumes", ["volume"]),
]

pages = {}
if os.environ.get("PAGES") and os.path.exists(os.environ["PAGES"]):
    pages = json.load(open(os.environ["PAGES"]))
marks = pages.get("marks", {})
texts = pages.get("texts", [])          # each page's text, from the first PDF
def pg(key):
    return str(marks.get(key, "00"))

s = open(SRC, encoding="utf-8").read()

# the chapters, their sections; marks for the pages
chapters = []
def chapter(m):
    sid, label, title, inner = m.group(1), m.group(2), m.group(3), m.group(4)
    secs = []
    def h2(hm):
        n = len(secs)
        key = f"{sid}-s{n}"
        secs.append((key, re.sub(r"<[^>]+>", "", hm.group(1))))
        return f'<h2 id="{key}"><span class="mk">@@{key}@@</span>{hm.group(1)}</h2>'
    inner = re.sub(r"<h2>(.*?)</h2>", h2, inner)
    chapters.append((sid, label, title, secs))
    inch = ""
    if secs and "<!--INCH-->" in inner:
        inch = '<div class="inch"><div class="lbl">In This Chapter</div><ul>' + "".join(
            f'<li><span>{html.escape(t)}</span><span class="pg">{pg(k)}</span></li>' for k, t in secs) + "</ul></div>"
    inner = inner.replace("<!--INCH-->", inch)
    inner = inner.replace('<div class="opener">', f'<div class="opener"><span class="mk">@@{sid}@@</span>', 1)
    return (f'<section class="{m.group(0).split(chr(34))[1]}" id="{sid}" style="page: p-{sid}" '
            f'data-label="{label}" data-title="{title}">{inner}</section>')
s = re.sub(r'<section class="chapter[^"]*" id="([^"]+)" data-label="([^"]+)" data-title="([^"]+)">(.*?)</section>',
           chapter, s, flags=re.S)

# the running footers: the page number outside, the chapter inside
css = ["<style>"]
for sid, label, title, secs in chapters:
    run = html.escape(title if sid == "index" else f"{label}: {title}").replace('"', "'")
    foot = "font-family: AG; font-weight: 300; font-size: 8.2pt; color: #5a5650;"
    css.append(f"@page p-{sid}:right {{ @bottom-right {{ content: counter(page); {foot} font-weight: 400; color: #1a1917; }}"
               f" @bottom-left {{ content: \"{run}\"; {foot} }} }}")
    css.append(f"@page p-{sid}:left {{ @bottom-left {{ content: counter(page); {foot} font-weight: 400; color: #1a1917; }}"
               f" @bottom-right {{ content: \"{run}\"; {foot} }} }}")
css.append("</style>")
s = s.replace("<!--PAGES-->", "\n".join(css))

# the contents
toc = []
for sid, label, title, secs in chapters:
    n = "" if sid == "index" else label
    toc.append(f'<a class="ent" href="#{sid}"><span class="n">{n}</span><span class="t">{html.escape(title)}</span><span class="pg">{pg(sid)}</span></a>')
    if secs and not sid.startswith("app"):
        toc.append('<div class="subs">' + "".join(
            f'<a class="sub" href="#{k}"><span>{html.escape(t)}</span><span class="pg">{pg(k)}</span></a>' for k, t in secs) + "</div>")
s = s.replace("<!--TOC-->", "\n".join(toc))

# the index: the pages where each entry's words are, from the preface on (not the index itself)
# whole words only ("star" is not "start"), with an ending: s, es, ed or ing
def word_re(w):
    return r"(?<![\w-])" + re.escape(w) + r"(?:s|es|ed|ing)?(?![\w])"
# 6, 7, 8, 9 as 6-9 (an en dash)
def page_ranges(ps):
    out, i = [], 0
    while i < len(ps):
        j = i
        while j + 1 < len(ps) and ps[j + 1] == ps[j] + 1:
            j += 1
        out.append(str(ps[i]) if j == i else f"{ps[i]}\u2013{ps[j]}")
        i = j + 1
    return ", ".join(out)
first = int(marks.get("preface", 0) or 0)
last = int(marks.get("index", 0) or 0)
ix = []
letter = ""
for entry, words in sorted(INDEX, key=lambda e: e[0].lstrip("0123456789").lower()):
    found = []
    for p, t in enumerate(texts, 1):
        if first and p < first:
            continue
        if last and p >= last:
            continue
        flat = re.sub(r"-\n", "", t).replace("\n", " ")
        if any(re.search(word_re(w), flat) for w in words):
            found.append(p)
    nums = page_ranges(found) if texts else "00, 00, 00"
    l = entry.lstrip("0123456789")[:1].upper()
    if entry[0].isdigit():
        l = "#"
    if l != letter:
        ix.append(f'<div class="letter">{l}</div>')
        letter = l
    if nums:
        ix.append(f'<div class="ix">{html.escape(entry)}, <span class="pp">{nums}</span></div>')
s = s.replace("<!--INDEX-->", "\n".join(ix))

# paths: the pictures and the style sheet, from build/manual
s = s.replace('src="../screens/', f'src="file://{DOCS}/screens/').replace('href="manual.css"', f'href="file://{DOCS}/manual/manual.css"')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(s)
print("build/manual/manual.html:", len(chapters), "chapters")
