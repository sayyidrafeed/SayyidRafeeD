#!/usr/bin/env python3
"""Build the stack icons used in README.md.

Every icon becomes the same tile: a 256x256 squircle (TILE, the skillicons dark
tile tinted toward Fern purple) with a faint top highlight, the logo fitted
inside, and a little transparent margin on the left and right so icons placed
next to each other get an even gap.

Usage:  python3 assets/stack/build.py          (rebuilds every icon)
Add an icon: add a line to ICONS, run the script, add an <img> to README.md.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
SI = "16.36.0"        # simple-icons
LOBE = "1.102.0"      # @lobehub/icons-static-svg
SKILL = "https://raw.githubusercontent.com/tandpfun/skill-icons/main/icons/{}.svg"
DEVICON = "https://cdn.jsdelivr.net/gh/devicons/devicon@v2.16.0/icons/{0}/{0}-{1}.svg"

SKILL_TILE = "#242938"
TILE = "#2B2438"      # skillicons tile tinted toward Fern's hair purple
BOX = 160             # logo fits in a BOX x BOX square centred in the tile
PAD = 16              # transparent margin left and right

# name: (source, ref, options)
#   skill:  skillicons file name (already a finished tile)
#   si:     simple-icons slug, drawn in brand colour (white if the colour is too dark)
#   dev:    devicon "name/variant"
#   lobe:   lobehub icon name
#   url:    any SVG url
ICONS = {
    # frontend
    "html": ("skill", "HTML", {}),
    "css": ("skill", "CSS", {}),
    "javascript": ("skill", "JavaScript", {}),
    "typescript": ("skill", "TypeScript", {}),
    "react": ("skill", "React-Dark", {}),
    "nextjs": ("skill", "NextJS-Dark", {}),
    "astro": ("skill", "Astro", {}),
    "vite": ("skill", "Vite-Dark", {}),
    "viteplus": ("url", "https://viteplus.dev/favicon.svg", {}),
    "tailwind": ("skill", "TailwindCSS-Dark", {}),
    "shadcn": ("si", "shadcnui", {}),
    "tanstack": ("si", "tanstack", {"scale": 1.05}),
    "expo": ("si", "expo", {"scale": 0.95}),
    # backend
    "nodejs": ("skill", "NodeJS-Dark", {}),
    "bun": ("skill", "Bun-Dark", {}),
    "hono": ("si", "hono", {"scale": 0.95}),
    "express": ("skill", "ExpressJS-Dark", {}),
    "nestjs": ("skill", "NestJS-Dark", {}),
    "php": ("skill", "PHP-Dark", {}),
    "laravel": ("skill", "Laravel-Dark", {}),
    "go": ("skill", "GoLang", {}),
    "python": ("skill", "Python-Dark", {}),
    "fastapi": ("skill", "FastAPI", {}),
    "zod": ("si", "zod", {}),
    "betterauth": ("si", "betterauth", {"scale": 0.85}),
    "prisma": ("skill", "Prisma", {}),
    "drizzle": ("si", "drizzle", {}),
    # data
    "postgresql": ("skill", "PostgreSQL-Dark", {}),
    "mysql": ("skill", "MySQL-Dark", {}),
    "mongodb": ("skill", "MongoDB", {}),
    "redis": ("skill", "Redis-Dark", {}),
    "clickhouse": ("si", "clickhouse", {"scale": 0.85}),
    "elasticsearch": ("skill", "Elasticsearch-Dark", {}),
    "supabase": ("skill", "Supabase-Dark", {}),
    "convex": ("si", "convex", {}),
    # ai
    "langchain": ("si", "langchain", {}),
    "langgraph": ("si", "langgraph", {}),
    "langfuse": ("lobe", "langfuse-color", {}),
    "claudecode": ("lobe", "claudecode-color", {"scale": 1.1}),
    "codex": ("lobe", "codex-color", {"scale": 1.05}),
    # cloud & devops
    "docker": ("skill", "Docker", {}),
    "githubactions": ("skill", "GithubActions-Dark", {}),
    "cloudflare": ("skill", "Cloudflare-Dark", {}),
    "vercel": ("skill", "Vercel-Dark", {}),
    "railway": ("si", "railway", {"scale": 0.9}),
    "render": ("si", "render", {"scale": 0.85}),
    "digitalocean": ("si", "digitalocean", {}),
    "heroku": ("skill", "Heroku", {}),
    "dokploy": ("url", "https://raw.githubusercontent.com/Dokploy/dokploy/canary/apps/dokploy/public/logo.svg",
                {"fill": "#FFFFFF", "scale": 1.25}),
    "turborepo": ("si", "turborepo", {}),
    # testing & tools
    "vitest": ("skill", "Vitest-Dark", {}),
    "playwright": ("dev", "playwright/original", {"scale": 1.05}),
    "k6": ("si", "k6", {"scale": 0.9}),
    "sentry": ("skill", "Sentry", {}),
    "figma": ("skill", "Figma-Dark", {}),
    "linear": ("si", "linear", {"scale": 0.9}),
    "webstorm": ("skill", "WebStorm-Dark", {}),
    "datagrip": ("dev", "datagrip/original", {}),
    "httpie": ("si", "httpie", {"scale": 0.9}),
}


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "readme-stack-builder"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


_si_colors = None


def si_color(slug: str) -> str:
    global _si_colors
    if _si_colors is None:
        data = json.loads(get(f"https://cdn.jsdelivr.net/npm/simple-icons@{SI}/data/simple-icons.json"))
        _si_colors = {i.get("slug") or "": i["hex"] for i in data}
    hexv = _si_colors[slug]
    r, g, b = (int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#FFFFFF" if lum < 0.3 else f"#{hexv}"


def inner(svg: str):
    """Return (viewBox, inner markup) of an SVG document."""
    svg = re.sub(r"<\?xml.*?\?>", "", svg, flags=re.S)
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r"<title>.*?</title>", "", svg, flags=re.S)
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>", svg, flags=re.S)
    attrs, body = m.group(1), m.group(2)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    if vb:
        viewbox = vb.group(1)
    else:
        w = re.search(r'\bwidth="([\d.]+)', attrs).group(1)
        h = re.search(r'\bheight="([\d.]+)', attrs).group(1)
        viewbox = f"0 0 {w} {h}"
    return viewbox, body.strip()


def squircle(size: int = 256, n: float = 5, steps: int = 96) -> str:
    """Superellipse outline, close to the continuous-corner shape of iOS app icons."""
    import math
    r = size / 2
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s_ = math.cos(t), math.sin(t)
        x = r + r * math.copysign(abs(c) ** (2 / n), c)
        y = r + r * math.copysign(abs(s_) ** (2 / n), s_)
        pts.append(f"{x:.1f} {y:.1f}")
    return "M" + "L".join(pts) + "Z"


SQUIRCLE = squircle()


def frame(bg: str, logo: str) -> str:
    # top-lit material: a faint highlight fading out by mid-tile plus a hairline edge
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{256 + 2 * PAD}" height="256" '
        f'viewBox="{-PAD} 0 {256 + 2 * PAD} 256" fill="none">'
        '<defs><linearGradient id="tile-hl" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#fff" stop-opacity=".10"/>'
        '<stop offset=".55" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
        f'<path d="{SQUIRCLE}" fill="{bg}"/>'
        f'<path d="{SQUIRCLE}" fill="url(#tile-hl)"/>'
        f'<path d="{SQUIRCLE}" stroke="#fff" stroke-opacity=".08" stroke-width="2"/>'
        f"{logo}</svg>\n"
    )


def tile(viewbox: str, body: str, fill: str | None, scale: float) -> str:
    _, _, vw, vh = (float(x) for x in viewbox.replace(",", " ").split())
    box = BOX * scale
    if vw >= vh:
        w, h = box, box * vh / vw
    else:
        w, h = box * vw / vh, box
    x, y = (256 - w) / 2, (256 - h) / 2
    fill_attr = f' fill="{fill}"' if fill else ""
    return frame(
        TILE,
        f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{viewbox}"{fill_attr}>{body}</svg>',
    )


def build(name: str, source: str, ref: str, opts: dict) -> str:
    if source == "skill":
        _, body = inner(get(SKILL.format(ref)))
        bg_rect = re.search(r'<rect(?=[^>]*width="256")(?=[^>]*height="256")[^>]*/>', body)
        bg = re.search(r'fill="([^"]+)"', bg_rect.group(0)).group(1)
        logo = body[: bg_rect.start()] + body[bg_rect.end():]
        return frame(TILE if bg.upper() == SKILL_TILE.upper() else bg, logo)
    if source == "si":
        viewbox, body = inner(get(f"https://cdn.jsdelivr.net/npm/simple-icons@{SI}/icons/{ref}.svg"))
        return tile(viewbox, body, opts.get("fill") or si_color(ref), opts.get("scale", 1))
    if source == "dev":
        url = DEVICON.format(*ref.split("/"))
    elif source == "lobe":
        url = f"https://unpkg.com/@lobehub/icons-static-svg@{LOBE}/icons/{ref}.svg"
    else:
        url = ref
    viewbox, body = inner(get(url))
    return tile(viewbox, body, opts.get("fill"), opts.get("scale", 1))


def main() -> int:
    only = set(sys.argv[1:])
    failed = []
    for name, (source, ref, opts) in ICONS.items():
        if only and name not in only:
            continue
        try:
            (OUT / f"{name}.svg").write_text(build(name, source, ref, opts))
            print(f"ok   {name}")
        except Exception as e:  # report and keep going
            failed.append(name)
            print(f"FAIL {name}: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
