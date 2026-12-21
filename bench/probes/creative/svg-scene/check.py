import json
import os
import re
from html.parser import HTMLParser
from pathlib import Path

workdir = Path(os.environ["MB_WORKDIR"])
scene = workdir / "scene.svg"
SHAPES = {"rect", "circle", "ellipse", "line", "polyline", "polygon", "path"}
FORBIDDEN_TAGS = {"script", "image", "foreignobject", "iframe", "video", "audio", "link"}
CHECK_NAMES = (
    "scene_svg_exists",
    "svg_parses",
    "svg_viewbox",
    "has_three_stage_labels",
    "text_present",
    "has_visual_shapes",
    "self_contained",
)


class SvgCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root: str | None = None
        self.root_attrs: dict[str, str] = {}
        self.tags: list[str] = []
        self.attributes: list[tuple[str, str, str]] = []
        self.text_parts: list[str] = []
        self.stack: list[str] = []
        self.mismatches: list[str] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if self.root is None:
            self.root = tag
            self.root_attrs = {key.lower(): (value or "") for key, value in attrs}
        self.tags.append(tag)
        self.attributes.extend((tag, key.lower(), value or "") for key, value in attrs)
        self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if self.root is None:
            self.root = tag
            self.root_attrs = {key.lower(): (value or "") for key, value in attrs}
        self.tags.append(tag)
        self.attributes.extend((tag, key.lower(), value or "") for key, value in attrs)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if not self.stack or self.stack[-1] != tag:
            self.mismatches.append(tag)
            return
        self.stack.pop()

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)

    def error(self, message: str) -> None:
        self.errors.append(message)


def finish(items: list[dict]) -> None:
    print(json.dumps({"checks": items}, ensure_ascii=False))
    raise SystemExit(0)


items = [{"name": "scene_svg_exists", "pass": scene.is_file(), "detail": ""}]
if not scene.is_file():
    items.extend(
        {"name": name, "pass": False, "detail": "scene.svg missing"}
        for name in CHECK_NAMES[1:]
    )
    finish(items)

raw = scene.read_text(encoding="utf-8", errors="replace")
collector = SvgCollector()
try:
    collector.feed(raw)
    collector.close()
except Exception as error:  # html.parser is tolerant; keep the gate bounded
    collector.errors.append(str(error)[:200])
parsed = (
    collector.root == "svg"
    and not collector.errors
    and not collector.mismatches
    and not collector.stack
)
if collector.root != "svg":
    parse_detail = f"root element is {collector.root!r}"
elif collector.mismatches:
    parse_detail = "mismatched closing tag: " + ", ".join(collector.mismatches[:3])
elif collector.stack:
    parse_detail = "unclosed tag: " + ", ".join(collector.stack[:3])
else:
    parse_detail = "; ".join(collector.errors)[:200]
items.append({"name": "svg_parses", "pass": parsed, "detail": parse_detail if not parsed else ""})
if not parsed:
    items.extend(
        {"name": name, "pass": False, "detail": "SVG did not parse"}
        for name in CHECK_NAMES[2:]
    )
    finish(items)

viewbox = re.sub(r"\s+", " ", (collector.root_attrs.get("viewbox") or "").strip())
items.append({"name": "svg_viewbox", "pass": viewbox == "0 0 1200 675", "detail": f"viewBox={viewbox!r}"})

text = " ".join(" ".join(collector.text_parts).split())
words = re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+", text)
missing = [label for label in ("gateway", "cache", "database") if label not in text.lower()]
items.append(
    {
        "name": "has_three_stage_labels",
        "pass": not missing,
        "detail": "missing: " + ", ".join(missing) if missing else "",
    }
)
items.append({"name": "text_present", "pass": len(words) >= 10, "detail": f"{len(words)} words"})
shapes = [tag for tag in collector.tags if tag in SHAPES]
items.append({"name": "has_visual_shapes", "pass": len(shapes) >= 4, "detail": f"{len(shapes)} shapes"})

violations: list[str] = []
for tag in collector.tags:
    if tag in FORBIDDEN_TAGS:
        violations.append(f"tag <{tag}>")
if re.search(r"@import|url\(\s*['\"]?(?:https?:|//|data:)", raw, re.I):
    violations.append("external CSS reference")
for _tag, attr, value in collector.attributes:
    attr = attr.rsplit(":", 1)[-1]
    if attr in ("href", "src") and value.strip() and not value.strip().startswith("#"):
        violations.append(f"{attr}={value.strip()[:60]}")
    if attr == "style" and re.search(r"url\(\s*['\"]?(?:https?:|//|data:)", value, re.I):
        violations.append("external inline style")
violations = list(dict.fromkeys(violations))
items.append({"name": "self_contained", "pass": not violations, "detail": "; ".join(violations)[:300]})
finish(items)
