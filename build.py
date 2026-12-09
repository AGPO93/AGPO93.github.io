"""Builds the site from content/ and templates/ into built-site/.

Usage: python build.py          build once
       python build.py serve    build, serve on localhost:8000, rebuild on change
"""
import http.server
import re
import shutil
import sys
import threading
import time
from functools import partial
from pathlib import Path

try:
    import markdown
    import yaml
    from jinja2 import Environment, FileSystemLoader
except ImportError as error:
    sys.exit(f"{error}\nInstall dependencies with: python -m pip install -r requirements.txt")

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUTPUT = ROOT / "built-site"
PORT = 8000
EXPERIENCE_URL = "/experience/"
REQUIRED_ROLE_FIELDS = ("title", "company", "role", "dates")
MEDIA_TYPES = ("video", "image")
PREVIEWS_URL = "/images/previews/"
YOUTUBE_ID = re.compile(r"(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})")
YOUTUBE_START = re.compile(r"[?&](?:t|start)=(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?(?:&|$)")
# A video inside an entry's text, on a line of its own: [video](YouTube link "caption")
BODY_VIDEO = re.compile(r'^([ \t]*)\[video\]\((\S+)(?: "([^"]*)")?\)[ \t]*$', re.MULTILINE)


# Returns (front matter dict, raw body) for a file with a leading --- block.
def split_front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path} must start with a --- front matter block")
    _, header, body = text.split("---", 2)
    return yaml.safe_load(header) or {}, body


# Returns only the front matter dict, for files that have no body (site.md, contact.md).
def read_meta(path):
    return split_front_matter(path)[0]


# Returns (front matter dict, body html).
def read_markdown(path):
    meta, body = split_front_matter(path)
    return meta, markdown.markdown(body.strip())


# Each role is a folder in content/ holding an index.md. Videos in the text become players.
def load_roles(env):
    video = env.get_template("macros.html").module.video
    roles = []
    for folder in sorted(p for p in CONTENT.iterdir() if (p / "index.md").exists()):
        meta, body = split_front_matter(folder / "index.md")
        media = meta.get("media")
        if media and media.get("type") == "video":
            media.update(youtube_video(media.get("src", "")))
        body_videos = []

        # Each video line becomes a placeholder paragraph, so it can also sit indented under a bullet.
        # The player replaces the placeholder once markdown has run.
        def player(match):
            found = {"src": match.group(2), "caption": match.group(3) or "", **youtube_video(match.group(2))}
            found["title"] = found["caption"] or "video"
            body_videos.append(found)
            return f"{match.group(1)}VIDEO-{len(body_videos) - 1}"

        body = markdown.markdown(BODY_VIDEO.sub(player, body.strip()))
        for i, found in enumerate(body_videos):
            body = body.replace(f"<p>VIDEO-{i}</p>", str(video(found, lazy=True)))
        roles.append({**meta, "slug": folder.name, "body": body, "body_videos": body_videos})
    return sorted(roles, key=lambda role: role.get("order", 0))


# The video ID and start time (in seconds) from any YouTube link: watch, youtu.be, embed or shorts.
def youtube_video(url):
    match = YOUTUBE_ID.search(url)
    start = YOUTUBE_START.search(url)
    seconds = sum(int(n or 0) * unit for n, unit in zip(start.groups(), (3600, 60, 1))) if start else 0
    return {"id": match.group(1) if match else None, "start": seconds}


# Fails with a message naming the file when a role would render incorrectly.
def validate_roles(roles):
    orders = {}
    for role in roles:
        where = f"content/{role['slug']}/index.md"
        for field in REQUIRED_ROLE_FIELDS:
            if not role.get(field):
                raise ValueError(f"{where}: missing required field '{field}'")
        media = role.get("media")
        if media and media.get("type") not in MEDIA_TYPES:
            raise ValueError(f"{where}: media type must be one of {', '.join(MEDIA_TYPES)}")
        for clip in ([media] if media and media["type"] == "video" else []) + role["body_videos"]:
            if not clip["id"]:
                raise ValueError(f"{where}: video src {clip.get('src') or '(empty)'} is not a YouTube link")
        images = [media["poster"]] if media and media.get("poster") else []
        images += [role["cover"]] if role.get("cover") else []
        if media and media["type"] == "image":
            images.append(media.get("src", ""))
        for image in images:
            if not (STATIC / image.lstrip("/")).is_file():
                raise ValueError(f"{where}: image {image or '(empty)'} not found under static/")
        if role.get("order") in orders:
            raise ValueError(f"{where}: order {role['order']} is already used by {orders[role['order']]}")
        orders[role.get("order")] = where


# The link preview text for an entry: its role, studio and highlights, so it updates with them.
def role_description(role):
    highlights = [h if h.split()[0].isupper() else h[0].lower() + h[1:] for h in role.get("highlights", [])]
    text = f"{role['role']} at {role['company']}"
    return text + (": " + ", ".join(highlights) if highlights else "") + "."


# An entry uses images/previews/<folder>.png for its link preview if there is one, else the site's.
def preview_image(slug):
    own = f"{PREVIEWS_URL}{slug}.png"
    return own if (STATIC / own.lstrip("/")).is_file() else f"{PREVIEWS_URL}site.png"


def write_page(env, url, template, **context):
    target = OUTPUT / url.strip("/") / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    html = env.get_template(template).render(path=url, **context)
    target.write_text(html, encoding="utf-8")


# Empties built-site/ without deleting the folder itself, which Windows refuses while a server uses it.
def clear_output():
    OUTPUT.mkdir(exist_ok=True)
    for entry in OUTPUT.iterdir():
        if entry.is_dir():
            shutil.rmtree(entry)
        else:
            entry.unlink()


# Empties built-site/ and copies in the static files and CNAME.
def prepare_output():
    clear_output()
    shutil.copytree(STATIC, OUTPUT, dirs_exist_ok=True)
    if (ROOT / "CNAME").exists():
        shutil.copy(ROOT / "CNAME", OUTPUT / "CNAME")


# Loads the content and renders every page.
def render_site():
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True)
    env.globals["experience_url"] = EXPERIENCE_URL
    site = read_meta(CONTENT / "site.md")
    roles = load_roles(env)
    validate_roles(roles)

    home_meta, home_body = read_markdown(CONTENT / "home.md")
    home = {**home_meta, "body": home_body}
    banner = (CONTENT / "banner.txt").read_text(encoding="utf-8").rstrip()
    # Every page but the entries shares the home page summary as its link preview text.
    common = {"site": site, "description": home["lede"], "preview": f"{PREVIEWS_URL}site.png"}
    write_page(env, "/", "home.html", **common, home=home, banner=banner)
    write_page(env, EXPERIENCE_URL, "experience-index.html", **common, roles=roles, title="experience")
    about = read_meta(CONTENT / "about.md")
    write_page(env, "/about/", "about.html", **common, about=about, title="about")
    contact = read_meta(CONTENT / "contact.md")
    write_page(env, "/contact/", "contact.html", **common, contact=contact, title="contact")
    for role in roles:
        write_page(env, f"{EXPERIENCE_URL}{role['slug']}/", "role.html", site=site, role=role, title=role["title"],
                   description=role_description(role), preview=preview_image(role["slug"]))


def build():
    prepare_output()
    render_site()
    print(f"built {len(list(OUTPUT.rglob('index.html')))} pages into {OUTPUT.name}/")


def newest_mtime():
    files = [p for d in (CONTENT, TEMPLATES, STATIC) for p in d.rglob("*") if p.is_file()]
    return max(p.stat().st_mtime for p in files)


def serve():
    build()

    def watch():
        seen = newest_mtime()
        while True:
            time.sleep(1)
            latest = newest_mtime()
            if latest != seen:
                seen = latest
                try:
                    build()
                except Exception as error:
                    print(f"build failed: {error}")

    threading.Thread(target=watch, daemon=True).start()
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(OUTPUT))
    print(f"serving http://localhost:{PORT}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler).serve_forever()


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["serve"]:
            serve()
        else:
            build()
    except ValueError as error:
        sys.exit(f"build failed: {error}")
