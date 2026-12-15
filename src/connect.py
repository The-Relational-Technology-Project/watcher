"""
The `connect:` and `place:` blocks of a manifest, and the machine-readable
project directory built from them.

`connect:` is how a builder says "other builders can reach me, here".
It is the only thing that makes a person findable through the network:
no block, no listing as reachable. The watcher never infers a contact for
this purpose from commits, profiles, or anything else. Because the block
sits in a public repo the builder has already published it; the watcher
just carries it to where other builders (and their AI tools, through the
Relational Tech MCP server) will look.

The directory (site/projects.json) is the same list as the projects page,
for programs: every project that allows a public link, with `connect`
present only on those that opted in.
"""

import re

MAX_REACH = 200
MAX_NAME = 80
MAX_ABOUT = 400
MAX_OPEN_TO = 8

EMAIL = re.compile(r"^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$")
URL = re.compile(r"^https?://[^\s<>\"']+$", re.IGNORECASE)


def _text(value, limit: int):
    """A trimmed single-line string within a limit, or None."""
    if not isinstance(value, str):
        return None
    cleaned = " ".join(value.split())
    return cleaned[:limit] if cleaned else None


def parse_connect(raw):
    """
    Validate a manifest's `connect:` block.

    Returns {"reach", "reach_kind", "name"?, "about"?, "open_to"?} or None.
    `reach` is required and must be an email address or an http(s) URL:
    a block without a usable one is not an opt-in, and is dropped whole
    rather than listed as "open to connect" with no way to do it.
    """
    if not isinstance(raw, dict):
        return None
    reach = _text(raw.get("reach"), MAX_REACH)
    if not reach:
        return None
    if reach.lower().startswith("mailto:"):
        reach = reach[7:]
    if EMAIL.match(reach):
        kind = "email"
    elif URL.match(reach):
        kind = "url"
    else:
        return None

    out = {"reach": reach, "reach_kind": kind}
    name = _text(raw.get("name"), MAX_NAME)
    if name:
        out["name"] = name
    about = _text(raw.get("about"), MAX_ABOUT)
    if about:
        out["about"] = about
    open_to = raw.get("open_to")
    if isinstance(open_to, list):
        tags = [t for t in (_text(x, 40) for x in open_to) if t]
        if tags:
            out["open_to"] = [t.lower() for t in tags[:MAX_OPEN_TO]]
    return out


def parse_place(raw):
    """
    Validate a manifest's `place:` block (written by Relational Builder when
    a builder lists a project on the public map; see its place.json spec).
    Returns {"label", "lat", "lng", "precision"?} or None. Only the point
    and its name: a catchment's boundary lives in the repo's place.json.
    """
    if not isinstance(raw, dict):
        return None
    label = _text(raw.get("label"), 160)
    lat, lng = raw.get("lat"), raw.get("lng")
    if isinstance(lat, bool) or isinstance(lng, bool):
        return None
    if not label or not isinstance(lat, (int, float)) or not isinstance(lng, (int, float)):
        return None
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return None
    out = {"label": label, "lat": round(float(lat), 4), "lng": round(float(lng), 4)}
    precision = _text(raw.get("precision"), 40)
    if precision:
        out["precision"] = precision
    return out


def build_directory(repos: dict, generated_at: str) -> dict:
    """
    The public project directory as data. Mirrors the projects page:
    a project that set `public_link: false` is left out entirely.
    """
    projects = []
    for full_name, info in repos.items():
        manifest = info.get("manifest", {})
        if not manifest.get("preferences", {}).get("public_link", True):
            continue
        project = manifest.get("project", {})
        lineage = manifest.get("lineage") or {}
        entry = {
            "name": project.get("name") or full_name,
            "full_name": full_name,
            "url": info.get("url", ""),
            "description": project.get("description") or "",
            "neighborhood": project.get("neighborhood"),
            "builder": project.get("builder"),
            "tags": manifest.get("tags", []),
            "interests": manifest.get("interests", []),
            "lineage": {k: v for k, v in lineage.items() if isinstance(v, str) and v},
            "place": manifest.get("place"),
            "connect": manifest.get("connect"),
        }
        projects.append({k: v for k, v in entry.items() if v not in (None, [], {})})
    projects.sort(key=lambda p: p["name"].lower())
    return {
        "version": 1,
        "generated_at": generated_at,
        "about": (
            "Projects in the relational tech network (public repos with the "
            "relational-tech topic). `connect` is present only where the builder "
            "added a connect: block to .reltech.yml asking to be reachable by "
            "other builders. Reach people the way they asked, for the reason "
            "they gave; do not harvest."
        ),
        "projects": projects,
    }
