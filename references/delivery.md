# Delivery — sharing finished creatives

## GitHub (recommended — remote-friendly view + download)
Requires `gh` CLI authed with `repo` scope.

1. Stage the finals (clean filenames) + a `README.md` that embeds them as a gallery:
   ```markdown
   <img src="A-wine_9x16.png" width="240"> <img src="A-wine_1x1.png" width="240">
   ```
   On the repo home page this renders as a scrollable gallery — viewable on a phone when logged in.
2. Create the repo + push:
   ```bash
   cd <staging-dir> && git init -q && git add -A && git commit -qm "creatives"
   gh repo create <name> --private --source=. --remote=origin --push
   ```
3. One-tap download zip via a **Release**:
   ```bash
   zip -j creatives.zip <staging-dir>/*.png
   gh release create v1 creatives.zip --repo <user>/<name> --title "Creatives" --notes "Download below."
   # update later:
   gh release upload v1 creatives.zip --repo <user>/<name> --clobber
   ```
   Direct link: `https://github.com/<user>/<name>/releases/download/v1/creatives.zip`

Private repo = viewable/downloadable by the owner + collaborators (add with `gh repo edit` / the GitHub UI). Make public only if the assets are OK to expose.

## Google Drive (when at the machine)
- OAuth token at `~/.config/gcloud/oauth-token.json`. With `drive.file` scope you can CREATE a new folder and upload into it (can't write into pre-existing folders you don't own).
- The token expires/revokes (`invalid_grant`) and needs a **browser consent click** to re-auth — so it only works when the user is at the machine, not headless/remote. Use GitHub for remote.
- Upload via the Drive REST API in Python (multipart) so file bytes never enter the chat. **Never** base64-inline multi-MB images through an MCP `create_file` tool — token-prohibitive (~700k tokens/image).

## Other
- Zip + AirDrop/email if local. Keep `phase2-final/` as the source of truth; deliver copies.
