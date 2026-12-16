# Publishing the web demo on GitHub Pages

The web front-end (`web/`) is static, so it can be published as it is. On Pages there is no Python server, so the
Attack lab **replays** the stored results of the real pipeline (all 48 attack and claim pairs, 230 variants, from
`web/data/attack_replay.json`) instead of running them. Everything else (landing story, claims, rings, results,
impact) works the same. Run the repository locally for live attacks (`python scripts/serve_web.py`).

## What the code does (D59)

- `python scripts/build_pages.py` copies `web/` to `build/pages/`, marks it static, removes the "needs a local server"
  banner, adds `.nojekyll`, and **fails** if any URL is root-relative (`/x`) or points at localhost, or if a file the
  page loads is missing. All URLs are relative, so it works at `https://<user>.github.io/<repo-name>/`.
- `python scripts/publish_pages.py` builds, then force-pushes the site as one commit to the **`gh-pages` branch** of
  the **`team`** remote (`--remote NAME` to choose another). No other branch is touched. The script reads the remote's
  *push* url and refuses, with an error, any url containing `HANINIMarwa/HackShield-Graduate-Hackathon-2026` or
  `NO_PUSH_TO_AXA_FORK`: the AXA submission fork is frozen and is never published to. `--dry-run` builds and commits in
  a temporary folder and pushes nothing.
  The `gh-pages` commit is authored with your own git identity (`git config user.name` and `user.email`); the script
  stops with an error if either one is not set.
- `python scripts/export_attack_replay.py` regenerates `web/data/attack_replay.json` (only needed after a change to the
  attacks or the pipeline; the output is deterministic).

## The clicks Marwa makes (once)

Condition: the repository must be public (GitHub Pages on a private repository needs a paid plan), and the branch
`gh-pages` must exist, so Reda runs `python scripts/publish_pages.py` first.

1. Open the repository on GitHub and click the **Settings** tab (top row, far right).
2. In the left sidebar click **Pages** (under "Code and automation").
3. Under "Build and deployment", set **Source** to **Deploy from a branch**, then set **Branch** to **`gh-pages`**,
   folder **`/ (root)`**, and click **Save**.
4. Wait one to two minutes and reload the page: a banner "Your site is live at ..." appears at the top, with the link
   `https://<owner>.github.io/<repo-name>/`. Open it and check the landing story, then **Attack lab**: the line under
   "Run attack" must say "Replay: stored results of the real pipeline".

To update the site later: run `python scripts/publish_pages.py` again (it replaces `gh-pages`; Pages redeploys in a
minute). Nothing in Settings changes.
