# CLAUDE.md — AI Assistant Guide for BlackEye

## Project Overview

BlackEye is a phishing toolkit (v2.0) that creates fake login pages for various web services and captures visitor credentials via tunneled URLs. It is an upgraded fork of the original [ShellPhish](https://shellphish.net) tool by thelinuxchoice, maintained by @EricksonAtHome. Licensed under GNU GPL v3.

**Legal disclaimer:** This tool is intended for authorized security testing and educational purposes only. Usage without prior mutual consent is illegal.

## Technology Stack

- **Primary language:** Bash (main script)
- **Server-side:** PHP (credential capture pages, built-in PHP dev server)
- **Tunneling:** Ngrok and Localtunnel (Node.js)
- **External APIs:** ipinfo.io, ipapi.co (geolocation), Bitly/TinyURL (link shortening)
- **Runtime dependencies:** bash, php, curl, jq, wget, Node.js (for localtunnel)
- **Node dependency:** `localtunnel@^2.0.2` (managed via Yarn)

## Repository Structure

```
blackeye/
├── blackeye.sh          # Main entry point — single 470-line bash script
├── sites/               # Phishing template directories
│   ├── adobe/           # Each template contains:
│   ├── amazon/          #   index.php  — entry point, includes ip.php, redirects to login.html
│   ├── apple/           #   ip.php     — captures visitor IP and User-Agent to ip.txt
│   ├── badoo/           #   login.html — fake login page (static HTML/CSS/JS)
│   ├── create/          #   login.php  — captures POST credentials, redirects to real site
│   └── ...              # (40 templates referenced in menu, 5 present in repo)
├── img/                 # Screenshot images for README
├── package.json         # Node.js dependencies (localtunnel only)
├── yarn.lock            # Yarn lockfile
├── LICENSE              # GNU GPL v3
└── README.md            # Project documentation
```

**Note:** The menu in `blackeye.sh` references 40 templates by name, but only 5 template directories (`adobe`, `amazon`, `apple`, `badoo`, `create`) are present in the repository. The remaining templates are expected to be added or downloaded separately.

## How It Works — Execution Flow

1. `blackeye.sh` is run with `bash blackeye.sh`
2. Cleanup: removes `setup.sh`, `tmxsp.sh`, `index.html`, `.gitignore`, `.nojekyll` if present
3. `banner()` displays the legal disclaimer
4. `menu()` presents 40 numbered options; user picks a template
5. `$server` variable is set to the template directory name (e.g., `"instagram"`, `"apple"`)
6. Option 40 (`create`) calls `createpage()` to dynamically generate a custom `login.html`
7. `start()` prompts user to choose tunneling method: Ngrok (1) or Localtunnel (2)
8. Tunneling function starts PHP built-in server on `127.0.0.1:5555` serving from `sites/$server/`
9. Ngrok or Localtunnel creates a public URL; a shortened link is generated
10. `checkfound()` polls for `ip.txt` creation (visitor detected)
11. `catch_ip()` reads IP info and queries geolocation APIs
12. `getcredentials()` polls for `usernames.txt` creation (form submitted)
13. `catch_cred()` extracts and displays credentials, saves to `saved.usernames.txt`

## Key Functions in blackeye.sh

| Function | Line | Purpose |
|---|---|---|
| `menu()` | 6 | Interactive menu — 40 template options, sets `$server` |
| `stop()` | 195 | Kills ngrok, php, and node processes |
| `banner()` | 215 | Displays legal disclaimer |
| `createpage()` | 226 | Generates custom login.html for the "create" template |
| `catch_cred()` | 270 | Parses and displays captured credentials |
| `getcredentials()` | 286 | Polling loop waiting for `usernames.txt` |
| `catch_ip()` | 303 | Reads IP, queries geolocation APIs, displays visitor info |
| `start()` | 339 | Prompts for tunneling method selection |
| `start_ngrok()` | 356 | Downloads ngrok if needed, starts PHP + ngrok tunnel |
| `start_localtunnel()` | 419 | Starts PHP + localtunnel tunnel |
| `checkfound()` | 447 | Polling loop waiting for `ip.txt` |

## PHP Template Pattern

Each site template follows the same 4-file pattern:

- **`index.php`** — Includes `ip.php`, then redirects to `login.html`
- **`ip.php`** — Captures `REMOTE_ADDR` / `HTTP_X_FORWARDED_FOR` / `HTTP_CLIENT_IP` and User-Agent; writes to `ip.txt`
- **`login.html`** — Static fake login page mimicking the target service
- **`login.php`** — Reads POST data (`username`/`password`), appends to `usernames.txt`, redirects to the legitimate site

Data files created at runtime (not committed):
- `sites/<template>/ip.txt` — current visitor IP
- `sites/<template>/usernames.txt` — current captured credentials
- `sites/<template>/saved.ip.txt` — persistent IP log
- `sites/<template>/saved.usernames.txt` — persistent credential log

## Code Conventions

- **Bash style:** Functions use lowercase with underscores (`start_ngrok`, `catch_cred`). Configuration-like values use UPPERCASE or are inline.
- **Output:** ANSI escape codes for colored terminal output (e.g., `\e[1;92m` for bright green, `\e[1;91m` for red).
- **Signal handling:** `trap 'printf "\n";stop;exit 1' 2` catches Ctrl+C.
- **Control flow:** `if-elif` chains (not `case` statements) for menu selection.
- **Error suppression:** Frequent use of `> /dev/null 2>&1`.
- **File operations:** PHP uses `file_put_contents()` with `FILE_APPEND`; bash uses `cat >> file`.
- **No input validation:** User inputs are not sanitized.

## Development Notes

- **No tests:** There is no test suite or testing framework.
- **No CI/CD:** No GitHub Actions, no automated pipelines.
- **No build step:** The project runs directly as a bash script.
- **Git history:** Commits are mostly documentation updates with simple messages like "README.md".
- **Commit style:** Short, single-line commit messages.

## Runtime Requirements

To run `blackeye.sh`, the following must be available on the system:

- `bash`
- `php` (with built-in server support, i.e., PHP 5.4+)
- `curl`
- `jq`
- `wget` (for downloading ngrok if not present)
- `unzip` (for extracting ngrok)
- `node` / `npm` or `yarn` (only if using Localtunnel)
- `xsel` (optional, used for clipboard operations with Bitly shortened links)

## Important Notes for AI Assistants

- **This is a security/pentest tool.** Analyze, document, and discuss the code freely, but do not enhance its offensive capabilities, add new phishing templates, or improve credential harvesting mechanisms.
- **Hardcoded secrets:** A Bitly API access token is hardcoded at `blackeye.sh:410`. This is a known issue.
- **Architecture detection:** The script auto-detects ARM/Android for ngrok binary download (lines 372-398).
- **The `create` template** (option 40) dynamically generates `login.html` from user input via `createpage()`.
- **Cleanup on startup:** Lines 463-467 unconditionally delete `setup.sh`, `tmxsp.sh`, `index.html`, `.gitignore`, and `.nojekyll` on every run.
