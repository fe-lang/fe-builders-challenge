"""Regenerate the README of every edition and the top-level README.

Each edition lives in its own directory named after the year (for example
2026/) with:
  edition.json   year, title, dates, announcement link, prizes by place
  header.md      intro text for the edition's README
  projects.json  one entry per submission: name, repo, commit, pitch, and
                 optionally place (1-3), shortlisted, unavailable

Usage: python3 scripts/build_readme.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORDINAL = {1: "1st", 2: "2nd", 3: "3rd"}


def link(p):
    return f"{p['repo']}/tree/{p['commit']}"


def owner(p):
    return p["repo"].removeprefix("https://github.com/").split("/")[0]


def by(p):
    return f"by [@{owner(p)}](https://github.com/{owner(p)})"


def build_edition(d):
    ed = json.loads((d / "edition.json").read_text())
    projects = json.loads((d / "projects.json").read_text())
    names = [p["name"].lower() for p in projects]
    lines = (d / "header.md").read_text().rstrip("\n").split("\n")

    winners = sorted((p for p in projects if "place" in p), key=lambda p: p["place"])
    if winners:
        lines += ["", "## Winners", ""]
        for p in winners:
            prize = ed.get("prizes", {}).get(str(p["place"]))
            place = ORDINAL.get(p["place"], f"{p['place']}th") + " place" + (f" ({prize})" if prize else "")
            lines.append(f"- **{place}: [{p['name']}]({link(p)})** {by(p)}")

    short = [p for p in projects if p.get("shortlisted")]
    if short:
        lines += ["", "## Shortlist", "",
                  f"The {len(short)} projects the jury reviewed in the final round, in alphabetical order:", ""]
        lines += [f"- [{p['name']}]({link(p)}) {by(p)}" for p in short]

    lines += ["", f"## All {len(projects)} submissions", "",
              "In alphabetical order. Each link opens the repository at the commit that was "
              "submitted and judged. Descriptions are the participants' own pitches.", ""]
    for p in projects:
        label = p["name"] + (f" ({owner(p)})" if names.count(p["name"].lower()) > 1 else "")
        mark = " 🏆" if "place" in p else (" ⭐" if p.get("shortlisted") else "")
        gone = " *(repository no longer available)*" if p.get("unavailable") else ""
        lines.append(f"- **[{label}]({link(p)})**{mark}{gone}: {p['pitch']}")
    lines += ["", "🏆 winner · ⭐ shortlisted", ""]
    (d / "README.md").write_text("\n".join(lines))
    return ed, projects, winners


def main():
    editions = sorted((d for d in ROOT.iterdir() if (d / "edition.json").exists()),
                      key=lambda d: d.name, reverse=True)
    lines = (ROOT / "scripts" / "index-header.md").read_text().rstrip("\n").split("\n")
    lines += ["", "## Editions", ""]
    for d in editions:
        ed, projects, winners = build_edition(d)
        w = ", ".join(f"[{p['name']}]({link(p)})" for p in winners)
        lines.append(f"- **[{ed['title']}]({d.name}/)** ({ed['dates']}): "
                     f"{len(projects)} submissions" + (f". Winners: {w}" if w else ""))
        print(f"{d.name}/README.md: {len(projects)} projects")
    lines += [""] + (ROOT / "scripts" / "index-footer.md").read_text().rstrip("\n").split("\n") + [""]
    (ROOT / "README.md").write_text("\n".join(lines))
    print("README.md: index of", len(editions), "edition(s)")


if __name__ == "__main__":
    main()
