#!/usr/bin/env python3
"""Render the YouTube Shorts block on each topic page from yt-shorts.json.

Run from the repo root:  python3 tools/yt_shorts.py
Re-running is safe: the block between the yt-shorts markers is replaced.
Uses plain string search (no regex) so the rest of each page stays untouched.
"""
import html, json, os, sys

CSS_START, CSS_END = "<!-- yt-shorts-css:start -->", "<!-- yt-shorts-css:end -->"
BLK_START, BLK_END = "<!-- yt-shorts:start -->", "<!-- yt-shorts:end -->"

CSS = CSS_START + """
<style>
  .yt-shorts{margin-top:34px;}
  .yt-shorts-head{font-family:'Frank Ruhl Libre',serif;font-weight:700;font-size:22px;color:#1e2a3d;margin-bottom:6px;}
  .yt-shorts-sub{font-size:14px;color:#6b6457;margin-bottom:16px;}
  .yt-shorts-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;}
  @media (max-width:760px){ .yt-shorts-grid{grid-template-columns:1fr;} }
  .yt-card{display:flex;align-items:center;gap:14px;text-decoration:none;
    background:linear-gradient(135deg,#1e2a3d,#2c3d55);border:1px solid rgba(201,151,31,.25);
    border-radius:14px;padding:16px 18px;box-shadow:0 8px 22px rgba(30,38,52,.12);
    transition:transform .18s ease, box-shadow .18s ease;}
  .yt-card:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(30,38,52,.2);}
  .yt-card-icon{flex-shrink:0;width:42px;height:42px;border-radius:10px;background:rgba(201,151,31,.18);
    display:flex;align-items:center;justify-content:center;color:#c9971f;}
  .yt-card-icon svg{width:22px;height:22px;}
  .yt-card-body{flex:1;min-width:0;}
  .yt-card-title{font-family:'Heebo',sans-serif;font-weight:600;font-size:15px;line-height:1.45;color:#f7f3e8;margin-bottom:3px;}
  .yt-card-desc{font-size:12.5px;color:#c3cad6;}
</style>
""" + CSS_END

ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10 9l5 3-5 3V9z" fill="currentColor"/></svg>'


def block(ids, videos):
    cards = []
    for vid in ids:
        t = html.escape(videos[vid])
        cards.append(
            f'        <a class="yt-card" href="https://www.youtube.com/shorts/{vid}" target="_blank" rel="noopener">\n'
            f'          <div class="yt-card-icon">{ICON}</div>\n'
            f'          <div class="yt-card-body">\n'
            f'            <div class="yt-card-title">{t}</div>\n'
            f'            <div class="yt-card-desc">סרטון קצר ביוטיוב — נפתח בטאב חדש</div>\n'
            f'          </div>\n'
            f'        </a>')
    return (f"    {BLK_START}\n"
            f'    <div class="yt-shorts">\n'
            f'      <div class="yt-shorts-head">סרטונים קצרים ביוטיוב</div>\n'
            f'      <div class="yt-shorts-sub">הסברים קצרים מערוץ tikshuv-CCNA על הנושאים של היחידה</div>\n'
            f'      <div class="yt-shorts-grid">\n' + "\n".join(cards) + "\n"
            f"      </div>\n"
            f"    </div>\n"
            f"    {BLK_END}")


def apply(path, ids, videos):
    s = open(path, encoding="utf-8").read()
    # CSS in <head>
    if CSS_START in s:
        a = s.index(CSS_START); b = s.index(CSS_END) + len(CSS_END)
        s = s[:a] + CSS + s[b:]
    else:
        h = s.index("</head>")
        s = s[:h] + CSS + "\n" + s[h:]
    blk = block(ids, videos)
    if BLK_START in s:
        a = s.index("    " + BLK_START); b = s.index(BLK_END) + len(BLK_END)
        s = s[:a] + blk + s[b:]
    else:
        f = s.index("\n  <footer>")
        d = s.rindex("\n  </div>", 0, f)
        s = s[:d] + "\n\n" + blk + s[d:]
    open(path, "w", encoding="utf-8").write(s)


def main():
    data = json.load(open("yt-shorts.json", encoding="utf-8"))
    for page, ids in data["pages"].items():
        if not os.path.exists(page):
            continue
        apply(page, ids, data["videos"])
        print("updated", page, len(ids))


if __name__ == "__main__":
    sys.exit(main())
