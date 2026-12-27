<p align="center">
  <img src="web/static/logo.svg" width="96" alt="watchtower logo">
</p>

<h1 align="center">watchtower</h1>

<p align="center">
  <b>Wide recon &amp; attack-surface monitoring</b> — subdomain enumeration, full DNS records + AXFR,
  HTTP probing, port scanning (naabu), and nuclei, stored in MongoDB with a local web UI.<br>
  <sub>Subdomains · DNS · HTTP · Ports · Nuclei · FastAPI · MongoDB · Jinja2 + HTMX + Pico.css</sub>
</p>

<p align="center">
  <img alt="built by AM¡N" src="https://img.shields.io/badge/built%20by-AM%C2%A1N-ff453a?style=for-the-badge">
  <img alt="python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=flat-square">
  <img alt="MongoDB" src="https://img.shields.io/badge/MongoDB-47A248?style=flat-square">
</p>

A **wide recon / attack-surface monitoring** system for bug bounty and penetration testing, built as an
extended version of `watch_narutow` with port scanning (`naabu`), full DNS records + AXFR, and a local
web UI on `http://localhost:5050`.

> Built by **AM¡N** — a Tokyo Tower (🗼) logo appears in the navbar, favicon, and UI footer, with a minimal
> dark theme and a red-orange accent.
> Set `AUTHOR_NAME` and `AUTHOR_URL` in `config/.env` to customize the credit.

---

## 1) Installation

### From GitHub (one-step)

```bash
git clone https://github.com/baamin204/watchtower.git
cd watchtower
./install.sh          # installs everything
./run.sh              # starts the UI at http://localhost:5050
```

`install.sh` is idempotent and can be re-run safely. It will:

1. Install Homebrew (on macOS, if missing) and the base packages.
2. Locate/install Python 3.10+, create `.venv`, and install `requirements.txt`.
3. Create `config/.env` from `config/.env.example` and set `WATCH_DIR` to the project folder.
4. Install/start MongoDB (Homebrew on macOS or `docker compose` when Docker is available).
5. Install/update the Go tools: `subfinder`, `dnsx`, `httpx`, `naabu`, `nuclei`, `gau`,
   `waybackurls`, `unfurl`, `cut-cdn` (patched build), and the nuclei templates.

Options: `./install.sh --skip-tools`, `--skip-mongo`, `--help`.

After installing you can also use the `wt` helper:

```bash
./scripts/wt install    # adds the `wt` command to ~/.local/bin
wt start                # starts MongoDB (if needed) and the UI
```

### Installing from a private repository

If this repository is private, the person installing it needs read access first. Pick one:

1. **Add them as a collaborator** (recommended for an ongoing setup):
   repo → **Settings → Collaborators → Add people**. Once they accept the invite they clone with
   their own GitHub account:
   ```bash
   # HTTPS: Git prompts for username + a Personal Access Token (or uses Git Credential Manager)
   git clone https://github.com/baamin204/watchtower.git
   # or SSH (after adding their SSH key to their GitHub account):
   git clone git@github.com:baamin204/watchtower.git
   ```
2. **Send a ZIP snapshot** (no GitHub account or collaborator access needed): repo → **Code → Download ZIP**,
   send the archive, then:
   ```bash
   unzip watchtower-main.zip && cd watchtower-main
   ./install.sh && ./run.sh
   ```
3. **Give a fine-grained read-only token** for this one repository (Contents: Read-only):
   ```bash
   git clone https://<TOKEN>@github.com/baamin204/watchtower.git
   ```
   Revoke the token when the install is done. Note that the token appears in shell history.
4. **Make the repository public** temporarily/permanently: repo → **Settings → General → Danger Zone →
   Change repository visibility**. Secrets (`.env`), runtime data, the chaos dataset, and personal
   target files are gitignored, but review the code once more before publishing.

The repository does not contain `config/.env`, `data/`, `chaos/`, or `programs/*.json`; `./install.sh`
creates `config/.env` from `config/.env.example` on the new machine.

### Manual installation

```bash
# 1. Python 3.10+ and virtualenv
python3.10 -m venv .venv && .venv/bin/pip install -r requirements.txt

# 2. Configuration
cp config/.env.example config/.env     # empty WATCH_DIR = this project folder

# 3. MongoDB (pick one)
brew tap mongodb/brew && brew install mongodb-community && brew services start mongodb-community
#   or: docker compose -f database/docker-compose.yml up -d

# 4. Go tools
bash scripts/install_tools.sh

# 5. UI
./run.sh
```

### Tools and versions

All external tools are installed at the latest version (`@latest`) via `scripts/install_tools.sh`.
At runtime the project prepends `~/go/bin` and `.venv/bin` to `PATH`, so no manual `PATH` setup is needed.

| Tool | Purpose | Tested version |
|---|---|---|
| `subfinder` | Passive subdomain discovery | v2.17.0 |
| `dnsx` | DNS resolution + records | v1.3.1 |
| `httpx` | HTTP probing (status/title/tech/favicon) | v1.13.1 |
| `naabu` | Port scanning | v2.8.0 |
| `nuclei` | Vulnerability scanning | v3.11.1 |
| `gau` + `unfurl` | Wayback/urlscan URLs (configurable via `GAU_PROVIDERS`) → subdomains | v2.2.4 |
| `waybackurls` | Wayback Machine | latest |
| `cut-cdn` | Detect IPs behind CDNs | v1.0.31 (patched) |
| `dig`, `curl`, `zsh` | macOS system tools | — |

> `crtsh` connects to the `crt.sh` PostgreSQL service first and automatically falls back to the crt.sh
> HTTP API if Postgres is busy (`max_client_conn`).
> AbuseIPDB sits behind Cloudflare and requires a logged-in browser session cookie. Set
> `ABUSEIPDB_SESSION` or `ABUSEIPDB_COOKIE` (including `cf_clearance` if needed) in `config/.env`.
> When empty, the source is skipped with a clear message instead of silently returning zero results.
> `gau` sources are configured with `GAU_PROVIDERS` (default `wayback,urlscan`) and `GAU_TIMEOUT`
> (default `12` seconds) in `config/.env`. If Archive.org rate-limits the current IP (HTTP 429) or gau
> fails, the reason is printed in the run log.

### Optional zsh aliases

```bash
export WATCH="/PATH/TO/watchtower"
alias watch_ui="$WATCH/.venv/bin/python $WATCH/app.py"
alias watch_enum_all="$WATCH/.venv/bin/python $WATCH/enum/watch_enum_all.py"
alias watch_ns_all="$WATCH/.venv/bin/python $WATCH/ns/watch_ns_all.py"
alias watch_dns_full_all="$WATCH/.venv/bin/python $WATCH/dns/watch_dns_full_all.py"
alias watch_http_all="$WATCH/.venv/bin/python $WATCH/http/watch_http_all.py"
alias watch_ports_all="$WATCH/.venv/bin/python $WATCH/ports/watch_ports_all.py"
alias watch_nuclei_all="$WATCH/.venv/bin/python $WATCH/nuclei/watch_nuclei_all.py"
```

### Start / stop with `wt`

`scripts/wt` is a small controller for the UI and MongoDB. Install it once; afterwards the
`wt` command works from any directory:

```bash
./scripts/wt install     # symlink → ~/.local/bin/wt
wt                       # interactive menu
```

| Command | What it does |
|---|---|
| `wt` | Menu: start/stop/restart app, start/stop/restart mongo, open dashboard |
| `wt status` | App 🟢/🔴, MongoDB 🟢/🔴, and any run in progress |
| `wt start` / `wt up` | Start MongoDB if needed, then the UI; waits until `:5050` answers |
| `wt stop` / `wt down` | SIGTERM the UI (asks first when a run is active) |
| `wt restart` | Restart the UI |
| `wt db up\|down\|restart\|status` | MongoDB only (asks before stopping: it is shared with other projects) |
| `wt all restart` | MongoDB and the UI |
| `wt logs [n]` | Tail `data/app.log` |
| `wt open` | Open `http://127.0.0.1:5050` |

`WT_PORT`, `WT_DB_PORT` and `WT_ASSUME_YES=1` (skip confirmations) are read from the
environment. Stopping the app kills a run in progress; the next start marks it as failed.

---

## 2) Project layout (what is where)

```
watchtower/
├── app.py                  FastAPI entrypoint: API + Web UI on 127.0.0.1:5050
├── install.sh              Install everything from scratch (GitHub clone → ready to run)
├── run.sh                  Start the UI (venv + tool PATH + MongoDB check)
├── watch.sh                Run all pipeline stages (for cron)
├── requirements.txt        Python dependencies (pinned, Python 3.10+)
├── scripts/
│   ├── wt                      Start/stop the UI + MongoDB (install as `wt`)
│   ├── install_tools.sh        Install/update the Go tools (latest)
│   └── install_cut_cdn.sh      Install cut-cdn with the checkUpdate patch
│
├── programs/               Program definitions (JSON): program_name, scopes, ooscopes
│   │                       (also managed from the UI at /targets; JSON files are gitignored)
│   ├── watch_sync_programs.py  Read JSON files and store them in MongoDB
│   ├── toyota.json
│   └── icollab.json
│
├── enum/                   Stage 1 — subdomain discovery
│   ├── watch_crtsh.py          From the crt.sh certificate database
│   ├── watch_subfinder.py      From passive sources
│   ├── watch_abuseipdb.py      From AbuseIPDB (requires a session cookie)
│   ├── watch_wayback.py        From the Wayback Machine
│   ├── watch_gau.py            From GetAllUrls
│   ├── watch_chaos.py          From the local chaos/ dataset
│   └── watch_enum_all.py       Run all sources for all programs
│
├── ns/                     Stage 2 — resolve and tag IPs
│   ├── watch_ns.py             dnsx → IPs + tag (public/cdn/private)
│   ├── watch_ns_all.py
│   ├── watch_ns_static_brute.py    Static brute-force (shuffledns + wordlist)
│   └── watch_ns_dynamic_brute.py   Permutation with dnsgen
│
├── dns/                    Stage 2b — full DNS records + AXFR
│   ├── watch_dns_full.py       A/AAAA/CNAME/MX/TXT/NS/SOA + zone transfer
│   └── watch_dns_full_all.py
│
├── http/                   Stage 3 — HTTP probing
│   ├── watch_http.py           httpx: status, title, tech, headers, favicon
│   └── watch_http_all.py
│
├── ports/                  Stage 3b — port scanning
│   ├── watch_ports.py          naabu on public live IPs
│   └── watch_ports_all.py
│
├── nuclei/                 Stage 4 — vulnerability scanning
│   ├── watch_nuclei.py
│   ├── watch_nuclei_all.py
│   ├── public-config.yaml      Scan config/templates
│   └── private_templates/      Custom templates (empty)
│
├── tools/                  Thin wrappers around external tools (no DB logic here)
│   ├── subfinder.py, crtsh.py, abuseipdb.py, wayback.py, gau.py
│   ├── dnsx.py, static_brute.py, dynamic_brute.py
│   ├── httpx.py, nuclei.py
│   ├── naabu.py
│   └── dns_records.py      Multi-record dnsx + dig AXFR
│
├── utils/                  Helpers
│   ├── run_command_in_zsh.py   Run commands via zsh (with capture/pipefail helper)
│   ├── check_scope.py          Scope check (always enforced)
│   ├── get_domain_name.py      Root domain via tldextract
│   ├── get_ip_tag.py           CDN / private / public classification
│   ├── paths.py                Tool directories, PATH, and environment setup
│   ├── send_discord_message.py Discord alerts
│   └── current_time.py
│
├── database/               Data layer (MongoDB + mongoengine)
│   ├── db.py                   Connection
│   ├── docker-compose.yml      MongoDB via Docker
│   ├── models/                 Programs, Subdomains, LiveSubdomains, Http,
│   │                           Ports, DnsRecord, Runs
│   ├── services/               Upserts (+ Discord alerts on new/changed data)
│   └── selectors/              Ready-made queries (for API and UI)
│
├── api/                    Read-only REST API (JSON or PlainText)
│   ├── programs.py, subdomains.py, lives.py, http.py
│   ├── ports.py, dns.py, runs.py
│   └── serializers.py
│
├── web/                    Web UI (Jinja2 + HTMX + Pico.css)
│   ├── routes.py               Pages + Run/Stop actions
│   ├── targets.py              Add/edit/delete programs from the UI (+ write JSON)
│   ├── adhoc.py                Temporary single-domain recon, separate from targets
│   ├── detail.py               Tab row readers (shared by program and ad-hoc views)
│   ├── runner.py               Background process runner + live log + Runs records
│   ├── commands.py             Build each stage command from the existing scripts
│   ├── templates/              base, index, targets, adhoc, program, runs, run_detail, changes, _log
│   └── static/                 style.css + logo.svg / favicon.svg (branding)
│
├── chaos/                  Prebuilt subdomain dataset (thousands of txt files — gitignored, optional)
├── config/                 config.py + .env (keys/webhook/DB/author) + .env.example
├── .venv/                  Virtualenv created by install.sh (gitignored)
└── data/runs/              UI run logs (created automatically, gitignored)
```

---

## 3) Pipeline (execution order)

```
programs  →  enum  →  ns  →  dns  →  http  →  ports  →  nuclei
   ↑          ↑       ↑      ↑        ↑        ↑         ↑
 JSON      subdomain resolve records  probe    ports    vulns
```

- `ns` always resolves the **apex domain** as well, not just subdomains; this matters most for
  single-site and ad-hoc recon.
- `http` probes both `public` and `cdn` live hosts, so sites behind Cloudflare still return their real
  title/tech/status.
- `ports` scans only `public` IPs (CDN IPs belong to the provider).
- CDN tagging is done with `cut-cdn`. If that binary fails for any reason, `get_ip_tag` falls back to
  `public`/`private` instead of crashing the whole stage.

> Note: `cut-cdn` v1.0.31 panics in its own update check when the GitHub page is unreachable. This
> setup installs a patched build. If you later run `go install github.com/ImAyrix/cut-cdn@latest` and
> the binary breaks, the stages above fall back gracefully and do not stop.

Run the full pipeline from a terminal (no zsh aliases required):

```bash
./watch.sh
# or stage by stage:
.venv/bin/python programs/watch_sync_programs.py
.venv/bin/python enum/watch_enum_all.py
.venv/bin/python ns/watch_ns_all.py
.venv/bin/python dns/watch_dns_full_all.py
.venv/bin/python http/watch_http_all.py
.venv/bin/python ports/watch_ports_all.py
.venv/bin/python nuclei/watch_nuclei_all.py
```

Each stage also has a single-domain entrypoint:

```bash
.venv/bin/python enum/watch_crtsh.py example.com
.venv/bin/python ns/watch_ns.py example.com
.venv/bin/python dns/watch_dns_full.py example.com
.venv/bin/python http/watch_http.py example.com
.venv/bin/python ports/watch_ports.py example.com
.venv/bin/python nuclei/watch_nuclei.py example.com
```

Scheduled runs with cron:

```cron
0 3 * * * /PATH/TO/watchtower/watch.sh >> /tmp/watchtower.log 2>&1
```

> `watch.sh` sets `PATH` to include `.venv/bin`, `~/go/bin`, and `/opt/homebrew/bin` itself.

---

## 4) Web UI

`./run.sh` (or `.venv/bin/python app.py`) → `http://localhost:5050`

| Page | Purpose |
|---|---|
| `/` | Program dashboard + counts + Run button (selected stages or full pipeline) + **↻ Update tools** button |
| `/targets` | Add / edit / delete programs from the UI (synced with both MongoDB and `programs/*.json`) |
| `/adhoc` | Temporary single-domain recon, separate from targets; results at `/adhoc/<domain>`, deletable in one click |
| `/program/<name>` | Tabs: Subdomains / Lives / HTTP / Ports / DNS + search |
| `/runs` | Run history, status, exit code |
| `/runs/<id>` | Live log (refresh every 2s with HTMX) + Stop button |
| `/changes` | Everything discovered in the last 24 hours (ports/services/hosts/subdomains) |
| `/docs` | Interactive API documentation |

Notes:

- **Stage selection with checkboxes**: tick each stage before running (or Select all). Stages always
  execute in pipeline order, not checkbox order. If a stage needs data from an earlier stage that is
  missing and the producing stage is not selected, a **dependency warning** appears under the form:
  `http` and `ports` need public live hosts (from `ns`), and `nuclei` needs `http` results.
- **Scope selection with checkboxes**: on each program page, the in-scope domains are listed with
  checkboxes and Select all. The selection applies to both **Run selected stages** and **Run full
  pipeline**. The dashboard also shows scope chips on every row (always visible), and **Run full** uses
  only the selected scopes. If no scope is selected, the buttons are disabled and a `Select at least one
  scope` warning is shown. Scopes are validated when a run is created; an unknown scope returns `400`.
  Selected scopes are stored and displayed in the Runs list (all scopes = empty/all).
- **HTTP tab filters** (display only, no rescanning): status (`200` / `2xx` / `3xx` / `4xx` / `5xx` / All),
  technology, page title, CDN-only, last 24 hours, and domain/subdomain search.
- **Pagination**: 50 / 100 / 200 / 400 / All per tab; filters are preserved in next/previous links.
- **Target management from `/targets`**: add/edit/delete programs with a name + scopes (one per line).
  No need to hand-write JSON or run sync manually — every change is written to both MongoDB and
  `programs/<name>.json` (JSON remains for CLI use and backups). Deleting with "delete data" checked
  also removes collected data.
- **Ad-hoc**: submit a single domain + stages at `/adhoc`; the same pipeline (full enum including
  crtsh/subfinder/abuseipdb/wayback/gau/chaos → ns → dns → http → ports → nuclei) runs without
  registering the domain in targets/dashboard, and results appear only at `/adhoc/<domain>`. A domain
  that is in scope of an existing target is rejected (run it from that target's page). The Delete button
  removes all data for that domain.
- **`↻ Update tools` button** on the dashboard runs `scripts/install_tools.sh` in the background and
  updates all Go tools (`subfinder`, `dnsx`, `httpx`, `naabu`, `nuclei`, `gau`, `waybackurls`, `unfurl`,
  patched `cut-cdn`) to the latest version. The live log appears at `/runs/<id>` as the
  "Update recon tools" stage. The button is disabled while another run is active.
- Runs execute in the **background** using the project's Python (`.venv/bin/python`) and the same CLI
  scripts.
- Only **one run** executes at a time (avoids resource pressure and rate limits).
- Each run's log is stored under `data/runs/`.
- Every run is recorded in the `Runs` collection (stage, command, status, exit_code, timestamps).
- If the server restarts mid-run, that run is marked `failed` at startup.

---

## 5) API

All routes are read-only. Add `?json=true` for JSON output; otherwise the response is PlainText
(line-by-line, convenient for piping into other tools).

```
GET /api/programs/all
GET /api/subdomains/all | /domain/{d} | /program/{p}
GET /api/lives/all | /fresh | /good | /provider/{p}
GET /api/live/subdomain/{s}
GET /api/http/all | /fresh | /provider/{p}
GET /api/ports/all | /fresh | /domain/{d} | /program/{p}
GET /api/dns/all | /fresh | /domain/{d} | /program/{p} | /subdomain/{s}
GET /api/runs/all?limit=100 | /api/runs/{id}
```

Examples:

```bash
curl -s 'http://127.0.0.1:5050/api/ports/program/toyota?json=true' | python3 -m json.tool
curl -s 'http://127.0.0.1:5050/api/subdomains/program/toyota' | httpx -silent
```

---

## 6) Data (MongoDB)

| Collection | Unique key | Contents |
|---|---|---|
| `programs` | `program_name` | scopes / ooscopes / config (`config.adhoc=true` marks a temporary ad-hoc domain, not a target) |
| `subdomains` | program + subdomain | providers (discovery sources) |
| `live_subdomains` | program + subdomain | IPs + tag (public/cdn/private) |
| `http` | program + subdomain | status, title, tech, headers, favicon, url |
| `ports` | program + subdomain + ip + port + protocol | Open ports |
| `dns_records` | no unique index (values can be large) | type, value, source (dnsx/axfr) |
| `runs` | — | stage, command, status, exit_code, log_path |

Discord alerts:

- New subdomain / new live host / new HTTP service
- Title, status code, or favicon changes
- **New open port**
- Nuclei output

---

## 7) Scope

- Scope checking is always enabled; there is no flag to disable it.
- The logic lives in `utils/check_scope.py` and is enforced in `upsert_subdomain`.
- Port scanning runs only against `public` live hosts; CDN and private IPs (owned by providers) are
  never scanned — both to reduce noise and to respect program scope.
- AXFR records are filtered with `is_in_scope` before being stored.

---

## 8) Troubleshooting

| Symptom | Fix |
|---|---|
| `Connection refused` in the UI | MongoDB is not running → `mongod --config /opt/homebrew/etc/mongod.conf --fork` |
| Docker MongoDB will not start | A local `mongod` already uses port 27017; pick one (local or `docker compose up -d`) |
| `naabu: command not found` | `bash scripts/install_tools.sh` (or `./install.sh`) — the project adds `~/go/bin` to PATH automatically |
| `tldextract` / `requests` missing | `.venv/bin/pip install -r requirements.txt` or `./install.sh` |
| Fresh install failed | Re-run `./install.sh`; its output shows which step failed |
| Tools are outdated | `./install.sh` (or `bash scripts/install_tools.sh`) updates everything to the latest version |
| Port 5050 is in use | `lsof -i :5050` → stop the old process, or change the port in `app.py` |
| AXFR always refused | Expected; most servers disable zone transfers. Checking it is harmless |
| `crtsh` slow or failing | It connects directly to crt.sh PostgreSQL; instability comes from the external service |
| No Discord alerts | Check `WEBHOOK_URL` in `config/.env` |

---

## 9) Privacy

- `config/.env` holds `WEBHOOK_URL`, DB settings, and optional session cookies — never commit or share it.
- Scan results are sensitive data; keep the repository and backups private.
- `data/runs/` stores run logs; include it in backups or clean it up as needed.

---

## Credits

- Built by **AM¡N**
- The AM¡N brand and the `Built by AM¡N` tag appear in the UI (navbar, footer, and `/docs`).
  To customize: set `AUTHOR_NAME` and `AUTHOR_URL` in `config/.env`.
- For GitHub publishing: `config/.env`, `data/`, `chaos/`, and `programs/*.json` are in `.gitignore`
  so keys, logs, and personal targets are never committed.
