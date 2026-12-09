#!/usr/bin/env python3
"""One-time sign-in for the daily skills sync.

Registers a new OAuth client on the ImagineArt auth server, signs in through your browser
(authorization code + PKCE S256), and stores IMAGINE_CLIENT_ID and IMAGINE_REFRESH_TOKEN as
GitHub Actions secrets with `gh secret set`. Token values are piped to gh and never printed.

Run it again whenever the sync fails with "refresh token rejected".

Usage: python3 scripts/auth-once.py [--repo imagine-art/skills]
Needs: Python 3.9+, gh signed in with admin rights on the repo.
"""
import argparse, base64, hashlib, http.server, json, secrets, subprocess, sys, urllib.parse, urllib.request, webbrowser

RESOURCE = "https://mcp.imagine.art/"
AS_METADATA = "https://auth.vyro.ai/apis/v1/mcp/.well-known/oauth-authorization-server"
SCOPE = "openid email mcp:tools"


def post(url, data, form=False):
    body = urllib.parse.urlencode(data).encode() if form else json.dumps(data).encode()
    ctype = "application/x-www-form-urlencoded" if form else "application/json"
    req = urllib.request.Request(url, body, {"content-type": ctype, "accept": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f"{url} failed: HTTP {e.code}")  # the body may echo a code or token, so it is not printed


def set_secret(repo, name, value):
    subprocess.run(["gh", "secret", "set", name, "--repo", repo], input=value.encode(), check=True,
                   stdout=subprocess.DEVNULL)
    print(f"Saved {name} to {repo}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="imagine-art/skills")
    repo = ap.parse_args().repo
    meta = json.load(urllib.request.urlopen(AS_METADATA, timeout=30))

    # Catch the browser redirect on a free local port.
    result = {}

    class Callback(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" not in q and "error" not in q:
                self.send_response(404); self.end_headers(); return
            result.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header("content-type", "text/plain"); self.end_headers()
            self.wfile.write(b"Signed in. You can close this tab and go back to the terminal.")

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Callback)
    redirect_uri = f"http://127.0.0.1:{server.server_port}/callback"

    client = post(meta["registration_endpoint"], {
        "client_name": "imagine-art/skills daily sync",
        "redirect_uris": [redirect_uri],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "token_endpoint_auth_method": "none",
        "scope": SCOPE,
    })
    client_id = client["client_id"]

    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(24)
    url = meta["authorization_endpoint"] + "?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": client_id, "redirect_uri": redirect_uri, "scope": SCOPE,
        "state": state, "code_challenge": challenge, "code_challenge_method": "S256", "resource": RESOURCE,
    })
    print("Opening the ImagineArt sign-in page. If no browser opens, visit:\n" + url)
    webbrowser.open(url)
    while not result:
        server.handle_request()
    server.server_close()

    if result.get("error"):
        sys.exit(f"Sign-in failed: {result['error']}")
    if result.get("state") != state:
        sys.exit("Sign-in failed: state mismatch")

    tokens = post(meta["token_endpoint"], {
        "grant_type": "authorization_code", "code": result["code"], "redirect_uri": redirect_uri,
        "client_id": client_id, "code_verifier": verifier, "resource": RESOURCE,
    }, form=True)
    if not tokens.get("refresh_token"):
        sys.exit("The token response has no refresh token; nothing saved.")

    set_secret(repo, "IMAGINE_CLIENT_ID", client_id)
    set_secret(repo, "IMAGINE_REFRESH_TOKEN", tokens["refresh_token"])
    print("Done. Run the 'Sync skills from MCP' workflow to test it.")


if __name__ == "__main__":
    main()
