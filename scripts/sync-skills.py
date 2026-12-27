#!/usr/bin/env python3
"""Sync skills/ from the ImagineArt MCP server, then reapply overrides/*.patch.

The server rotates refresh tokens, so the script refreshes once and saves the new refresh token
back to the repo secret before making any other call. All tool calls then go through one MCP
session, one at a time. Our frontmatter is kept; only the body under it is replaced.

Env: IMAGINE_CLIENT_ID, IMAGINE_REFRESH_TOKEN, SECRETS_PAT (fine-grained PAT with Secrets
read/write on this repo), GITHUB_REPOSITORY (default imagine-art/skills).
Token values are never printed.
"""
import json, os, pathlib, re, subprocess, sys, time, urllib.parse, urllib.request

MCP = "https://mcp.imagine.art"
TOKEN_URL = "https://auth.vyro.ai/apis/v1/mcp/token"
ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
REF = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
FRONTMATTER = re.compile(r"^---\n.*?\n---\n", re.S)
# Skills written in this repo, not served by the MCP: left out of the comparison and never synced.
REPO_OWNED = {"app-icons", "game-sprites", "hero-images", "sfx", "store-screenshots", "video-loops", "voiceover"}


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def refresh():
    form = {"grant_type": "refresh_token", "refresh_token": os.environ["IMAGINE_REFRESH_TOKEN"],
            "client_id": os.environ["IMAGINE_CLIENT_ID"]}
    req = urllib.request.Request(TOKEN_URL, urllib.parse.urlencode(form).encode(),
                                 {"content-type": "application/x-www-form-urlencoded", "accept": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        fail(f"refresh token rejected (HTTP {e.code}). Run scripts/auth-once.py to sign in again.")


def save_refresh_token(token):
    repo = os.environ.get("GITHUB_REPOSITORY", "imagine-art/skills")
    env = {**os.environ, "GH_TOKEN": os.environ["SECRETS_PAT"]}
    for attempt in range(3):
        r = subprocess.run(["gh", "secret", "set", "IMAGINE_REFRESH_TOKEN", "--repo", repo], input=token.encode(),
                           env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if r.returncode == 0:
            print("Saved the rotated refresh token")
            return
        time.sleep(5 * (attempt + 1))
    # The old token is already spent, so the chain is broken until someone signs in again.
    fail("could not save the rotated refresh token. Run scripts/auth-once.py to sign in again.")


def response_event(stream, request_id):
    """Read one matching JSON-RPC response, not the last line of an SSE stream."""
    data = []
    for raw_line in stream:
        line = raw_line.decode("utf-8").rstrip("\r\n")
        if not line:
            if data:
                try:
                    msg = json.loads("\n".join(data))
                except json.JSONDecodeError:
                    fail("MCP returned malformed SSE data")
                data = []
                if isinstance(msg, dict) and msg.get("id") == request_id:
                    return msg
            continue
        if line.startswith("data:"):
            value = line[5:]
            data.append(value[1:] if value.startswith(" ") else value)
    fail(f"MCP stream ended without response id {request_id}")


class Session:
    def __init__(self, access_token):
        self.token, self.sid, self.n = access_token, None, 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                "clientInfo": {"name": "imagine-art-skills-sync", "version": "1"}})
        self.rpc("notifications/initialized", notify=True)

    def rpc(self, method, params=None, notify=False):
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        if not notify:
            self.n += 1
            body["id"] = self.n
        headers = {"content-type": "application/json", "accept": "application/json, text/event-stream",
                   "authorization": "Bearer " + self.token, "mcp-protocol-version": "2025-06-18"}
        if self.sid:
            headers["mcp-session-id"] = self.sid
        try:
            r = urllib.request.urlopen(urllib.request.Request(MCP, json.dumps(body).encode(), headers), timeout=120)
        except urllib.error.HTTPError as e:
            fail(f"MCP {method} failed: HTTP {e.code}")
        with r:
            self.sid = self.sid or r.headers.get("mcp-session-id")
            if notify:
                return None
            if "text/event-stream" in r.headers.get("content-type", ""):
                msg = response_event(r, body["id"])
            else:
                msg = json.load(r)
                if not isinstance(msg, dict) or msg.get("id") != body["id"]:
                    fail(f"MCP {method} returned an unexpected response id")
        if "error" in msg:
            fail(f"MCP {method} error: {msg['error']}")
        return msg["result"]

    def call(self, tool, args):
        res = self.rpc("tools/call", {"name": tool, "arguments": args})
        if res.get("isError"):
            fail(f"{tool} {args} returned an error: {res['content'][0]['text'][:200]}")
        return res.get("structuredContent") or json.loads(res["content"][0]["text"])


def with_newline(text):
    return text if text.endswith("\n") else text + "\n"


def sync_skill(session, name):
    data = session.call("get_skill_instructions", {"skill": name})
    if data.get("skill") != name or not data.get("instructions_markdown"):
        fail(f"unexpected get_skill_instructions response for {name}")
    body = with_newline(data["instructions_markdown"])

    skill_md = SKILLS / name / "SKILL.md"
    front = FRONTMATTER.match(skill_md.read_text())
    if not front:
        fail(f"{skill_md} has no frontmatter to keep")
    skill_md.write_text(front.group(0) + "\n" + body)

    # Follow reference links transitively, as validate-skills.yml does.
    refs, queue = {}, REF.findall(body)
    while queue:
        ref = queue.pop(0)
        if ref in refs:
            continue
        f = session.call("get_skill_file", {"path": "references/" + ref, "section": "all"})
        if f.get("mode") != "file" or f.get("path") != "references/" + ref or "content" not in f:
            fail(f"unexpected get_skill_file response for {name}/references/{ref}")
        refs[ref] = with_newline(f["content"])
        queue += REF.findall(f["content"])

    ref_dir = SKILLS / name / "references"
    if ref_dir.is_dir():
        for old in ref_dir.glob("*.md"):
            if old.name not in refs:
                old.unlink()
    if refs:
        ref_dir.mkdir(exist_ok=True)
        for ref, text in refs.items():
            (ref_dir / ref).write_text(text)
    print(f"{name}: SKILL.md + {len(refs)} reference files")


def apply_overrides():
    for patch in sorted((ROOT / "overrides").glob("*.patch")):
        r = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            fail(f"override {patch.name} no longer applies; update or remove it.\n{r.stderr}")
        print(f"Applied override {patch.name}")


def main():
    tokens = refresh()
    if tokens.get("refresh_token"):
        save_refresh_token(tokens["refresh_token"])
    session = Session(tokens["access_token"])

    catalog = session.call("get_skill_instructions", {})["instructions_markdown"]
    served = set(re.findall(r"^- `/([a-z0-9-]+)`", catalog, re.M))
    local = {p.name for p in SKILLS.iterdir() if p.is_dir()} - REPO_OWNED
    if served != local:
        # A new skill needs frontmatter and a marketplace entry, so a person adds or removes it.
        fail(f"server skills differ from skills/: only on server {sorted(served - local)}, only here {sorted(local - served)}")

    for name in sorted(local):
        sync_skill(session, name)
    apply_overrides()


if __name__ == "__main__":
    main()
