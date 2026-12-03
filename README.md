# grc-evidence-collector

Automated compliance evidence collection for GitHub repositories, mapped to NIST 800-53 and SOC 2, with tamper-evident storage and a live dashboard.

**Live dashboard:** https://cowboyqueen.github.io/grc-evidence-collector/

![Compliance dashboard](docs/images/dashboard.png)

## Why I built this

Audit evidence is usually collected by hand. Someone takes screenshots of settings, saves them in a folder, and hopes nobody asks how they know the files weren't changed. This project collects the evidence automatically every week, maps each result to the controls it supports, and stores it so that nobody can change or delete it, including me.

## How it works

```mermaid
flowchart LR
    A[GitHub API] --> B[collector.py<br/>runs the checks]
    B --> C[Evidence JSON<br/>+ SHA-256]
    C --> D[S3 Object Lock<br/>compliance mode, 2 years]
    C --> E[report.py<br/>builds the dashboard]
    D -. lock verified .-> E
    E --> F[GitHub Pages]
```

1. Every Monday a GitHub Actions workflow runs the collector against two repositories. One is this repo. The other, `audit-target-demo`, is set up to fail so the dashboard shows real findings.
2. Each check returns pass, fail, or error. **If a check can't verify a control, the result is error, never pass.**
3. The results are saved as a JSON evidence file with a SHA-256 fingerprint and uploaded to an S3 bucket with Object Lock in compliance mode.
4. The dashboard is rebuilt and published. On GitHub runs it asks S3 for the lock on that exact file and shows the retain-until date. It only claims what it checked.
5. If any check returns error, the run fails so a broken collector gets noticed.

GitHub connects to AWS through OIDC, so no long-term AWS keys exist anywhere.

## Controls covered

| Check | What it verifies | NIST 800-53 | SOC 2 | Severity |
|---|---|---|---|---|
| GH-01 | Default branch is protected | CM-3, CM-5 | CC8.1 | High |
| GH-02 | Pull requests require review | CM-3, SA-10 | CC8.1 | Medium |
| GH-03 | Secret scanning is enabled | IA-5, SI-4 | CC6.1 | High |
| GH-04 | Dependabot security updates are enabled | RA-5, SI-2, SI-5 | CC7.1 | High |

Checks are defined in `controls.yaml`. Adding a check means adding it there and writing one function.

## Evidence integrity

Evidence is protected in three layers.

- **Fingerprints:** every evidence file gets a SHA-256 hash, saved next to it as a `.sha256` file
- **Hash-chained ledger:** on my laptop, every fingerprint is appended to a ledger where each entry includes the hash of the one before it. The file is append-only at the OS level and owned by a separate service account. `verify_evidence.py` checks the whole chain and every file.
- **S3 Object Lock:** evidence uploaded from GitHub is locked in compliance mode for 2 years. Nobody can shorten or remove the lock, including the account owner.

Evidence files are created once and never overwritten. When I found a duplicate ledger entry during testing, I documented it instead of erasing it, because that is how an audit trail is supposed to work.

More detail is in [docs/aws-evidence-store.md](docs/aws-evidence-store.md).

## Exceptions

Some fails are accepted risks. They are tracked in `exceptions.yaml` with an owner, compensating controls, residual risk, and a review date. The dashboard shows them as accepted risk instead of hiding them.

For example, EXC-001 covers GH-02 on this repo. It is a solo project and GitHub doesn't allow approving your own pull request, so every change still goes through a pull request on a protected branch and the exception is reviewed by 2027-01-31.

## Running it yourself

You need Python 3.12 and a fine-grained GitHub token with read access to the repositories you want to check.

```bash
git clone https://github.com/CowboyQueen/grc-evidence-collector.git
cd grc-evidence-collector
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "GITHUB_TOKEN=your-token-here" > .env
```

Edit `REPOS` in `collector.py` to point at your own repositories.

### One-time ledger setup

The ledger lives outside the project folder and is owned by a separate account that nobody can log in as. My own account can read the ledger but can only add to it through one exact command.

```bash
sudo useradd --system --shell /usr/sbin/nologin grc-collector
sudo usermod -aG grc-collector "$USER"
sudo install -d -o root -g grc-collector -m 750 /var/lib/grc-ledger
sudo install -o grc-collector -g grc-collector -m 640 /dev/null /var/lib/grc-ledger/ledger.jsonl
sudo chattr +a /var/lib/grc-ledger/ledger.jsonl
sudo visudo -f /etc/sudoers.d/grc-ledger
```

Add this line in the sudoers file, with your username:

```
youruser ALL=(grc-collector) NOPASSWD: /usr/bin/tee -a /var/lib/grc-ledger/ledger.jsonl
```

Log out and back in so the new group takes effect. On WSL, run `wsl --shutdown` from PowerShell and reopen Ubuntu.

What each piece does:

- **The account** has no login shell, so it can only be used through the sudoers rule
- **The folder** is owned by root, so the collector account can't create or delete files in it
- **The ledger file** can only be written by the collector account, and my account can read it through the group
- **`chattr +a`** makes the file append-only. Even the owner can't edit or truncate it.
- **The sudoers rule** allows exactly one command, appending with `tee -a` to that one file

### Run it

```bash
python collector.py
python verify_evidence.py
python report.py
```

The dashboard is written to `site/index.html`.

## Project files

| File | What it does |
|---|---|
| `collector.py` | Runs the checks and saves, fingerprints, and uploads evidence |
| `controls.yaml` | Check catalog with control mappings |
| `exceptions.yaml` | Accepted risks |
| `ledger.py` | Appends to the hash-chained ledger |
| `verify_evidence.py` | Verifies the ledger chain and every evidence file |
| `report.py` | Builds the dashboard and checks the S3 lock on GitHub runs |
| `templates/dashboard.html.j2` | Dashboard template |
| `.github/workflows/weekly-evidence.yml` | Weekly run, upload, and publish |
| `aws/evidence-writer-policy.json` | Sample IAM policy for the collector |
| `docs/aws-evidence-store.md` | How the AWS evidence store is set up and why |
| `BUILD_LOG.md` | Every step of the build, including what went wrong |

## What I would add next

- ISO 27001 Annex A mappings alongside NIST and SOC 2
- Checks for AWS itself, like CloudTrail and IAM settings
- OSCAL output so results can feed other GRC tools
- An alert when a check moves from pass to fail
- A GitHub App instead of a personal access token

## Build log

I built this one step at a time and wrote down every step, including the mistakes. The full record is in [BUILD_LOG.md](BUILD_LOG.md).

## About me

I'm Juanita, a security professional with 8 years in IT security, moving into GRC engineering. I built and managed a cybersecurity program aligned to NIST CSF and the CIS Controls. I'm working toward the AWS Certified Cloud Practitioner, and next the GRC Engineering Club's CGE-AUD and CGE-P certifications and their hands-on project. This project is how I'm learning to turn controls into code.

[Portfolio](https://cowboyqueen.github.io) · [LinkedIn](https://www.linkedin.com/in/juanita-lacefield-48669a26/)
