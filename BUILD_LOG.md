# Build Log: GRC Evidence Collector

A public record of building a compliance automation tool from scratch,
with the GRC control behind each step.

## Step 1: Checked my toolchain — 10-20- 2026
**Goal:** Confirm toolchain before building
**What I did:** Checked Git and Python versions in Cursor's terminal
**What I learned:** python and python3, and what "not on the PATH" means (the system did not find a program by name)
**GRC connection:** This is a mini baseline configuration check. Before trusting a system, you record what's installed and which version. That is NIST 800-53 CM-2 (Baseline Configuration) and CM-8 (System Component Inventory)
**Obstacle:** Python not sound and resolved with Python3. Found I was in Cursor's cloud and not my machine (ties to CM-8, system boundary). Knowing exactly where a system runs is a beginning question in any audit.

## Step 2: Setup WSL and configure Git — 10-20-2026
**Goal** Setup Linux environment and configure Git so work is attributed to me
**What I did:** Installed WSL with Ubuntu 24.04.5 LTS (Windows Powershell as admin wsl --install, then wsl --update)
Created my Linux user and patched the system with (sudo apt update && sudo apt upgrade -y)
Moved from Windows filesystem (/mnt/c/users/) to my Linux home folder (~) since projects run faster and to avoid line-ending issues
Configured Git with
    My name
    my GitHub noreply email, so my real email remains private
    {main} as the default branch
    {core.autocrlf input} to handle Windows vs Linux line endings
**What I learned:** How to read the shell prompt username@machine:location
Nothing after a command usually means it was successful
A "usage" message means bad syntax, not that it is broken
To check what a command saved instead of assuming it worked
**GRC connection:** SI-2 (Flaw remediation): patched the system before using it
Selecting an LTS release: auditors ask if a system runs vendor supported versions
AU-3/CM-3: every commit is attributable to a named author which  is the audit trail
Private email- privacy-by-design choice
**Obstacle:** WSL was not installed yet, so I installed
Pasting several {git config} commands at once failed with a usage error, and confirmed nothing was saved. fixed with typing one at a time and verifying each one. 
Connected WSL to GitHub with an SSH key. To eventually push code, you need to authenticated. An SSH key is a pair. Private key remains on the device and public key goes to GitHub

## Step 3: SSH key created and authenticated to GitHub — 10-20-2026
**Goal:** Connect securely to prepare for push to GitHub
**What I did:** Created a connection to GitHub on my device by creating an SSH key fingerprint
**What I learned:** How to create the public/private key and hands-on understanding of why private never leaves my device
**GRC connection:** IA-2 (Identification and Authentication), IA-5 (Authenticator Management:the passphrase protects the key), and verifying the host fingerprint guards against impersonation, as in SC-23 (Session Authenticity)
**Obstacle:** No obstacles to report getting this completed

## Step 4: Create Project repository —10-21-2026
**Goal:** Create and clone a repo
**What I did:** Created a repository in GitHub named "grc-evidence-collector" and added README file, .gitignore with a Python template and MIT license. selected SSH address and created the projects folder and connected GitHub with copied address. Inspected with {ls -la} and {git log --oneline}. Opened in Cursor from WSL and confirmed connection at the bottom left shows WSL:Ubuntu-24045
**What I learned:** A repository is the project files along with the history and stored in a hidden folder.
A license tells others how they can use and public repos should always include one
Every commit has a unique ID
{HEAD -> main, original/main means local and GitHub copy are synced}
**GRC connection:** CM-3 (Configuration Change Control) version control gives complete and ordered history of all changes
AU-9 (Protection of Audit Info) Commit IDs are content hashes so if altered, IDs change. That is the same tamper IDs an evidence collector uses with SHA-256. {.gitignore} is a preventative control against leaking secrets, relating to IA-5 (Authenticator Management) and SC-28 (Protection of Information at Rest) 
**Obstacle:** Has a typo for the {git log}. Typed "online" instead of "oneline", Git errored as "unrecognized argument" rather than guessing. Cursor's New Text File creates and unnamed file with no location; New File in the Explorer panel is best.

## Step 5: Complete first push to Git — 10-21-2026
**Goal:** Open the project in Cursor, create the build log, commit and push
**What I did:** Completed the first full cycle of a real change to the project, that will continue in each push (edit->stage->commit->push). Created a file in Cursor within the project. added all steps completed thus far, and completed a push to the Github repo
**What I learned:** How to connect create a file within the project. How to save changes and to preview before push. Stage {git add} which is a review before completing a push.
**GRC connection:** Staging is a purposeful review point where you choose what goes into the change, which is the same idea CM-3 (Configuration Change Control) reviewing changes before approval
**Obstacle:** No obstacles to report getting this completed

## Step 6: Setup Python virtual environment — 10-22-2026
**Goal:** Create a virtual environment to have a private folder of libraries just for this project
**What I did:** Installed venv tool, created hidden folder, and turned it on. Did the [.gitignore] so it does not got to GitHub
**What I learned:** What a virtual environment is, what a requirements file does, and that [pip list] shows dependencies that were not directly requested
**GRC connection:** a requirements file is a software inventory (CM-8, SR-4 supply chain)
**Obstacle:** No obstacles in completing.

## Step 7: Write the control catalog — 10-22-2026
**Goal:** create a file that includes mapped controls, validate and commit
**What I did:** Created a yaml control folder. Created 4 controls mapped to NIST 800.53 and SOC2 in yaml. 
**What I learned:** YAML syntax, that keys are case, and indentation sensitive and how to read NIST controls
**GRC connection:** control mapping, "test once, comply many,"and that each mapped control is a claim you must be able to defend to and explain during audits
**Obstacle:** First round included a stray yaml line; Description vs description (case sensitivity matters). It is not the amount of controls, overlapping. It inflates coverage and falls apart during the testing phase. Short and defensible is best.

## Step 8: First call to the GitHub API — 10-22-2026
**Goal:** Creating the code that walks through the catalog
**What I did:** Made sure secrets cannot be committed (before creating any),create a fine-grained, read-only 90-day token, and stored it in an ignored [.env]; made first authenticated API call
**What I learned:** What an API is in action, status codes (200,401,404), and how to check and store secrets and to never have them inside the code
**GRC connection:** AC-6 (Least Privilege), IA-5 (Authenticator Management) (rotation via expiry), preventative controls on secrets(ignored before creation), and verifying with {git check-ignore} rather than assuming
**Obstacle:** Had a stray space in original check on [collector.py] without saving. Changes made and saved

## Step 9: First real control check, GH-01 — 10-23-2026
**Goal:** My first automated control check and prove it can detect a real gap
**What I did:** added load_catalog() so the script reads controls.yaml; catalog now drives the output, wrote check_branch_protected() which asks the GitHUb API about the [main] branch and turns into pass (200) /fail (404) /error (403)
-Ran it FAIL-added a classic branch protection rule on GitHub- ran it again PASS
Committed: Add GH-01 branch protection checked mapped to CM-3, CM-5, CC8.1
**What I learned:** How to read a traceback bottom-up: the last line says what went wrong, the line above says where. Scope: variables created inside a function only exist inside it In [module] vs [main] in a traceback shows where code is running
Reviewing the whole file finds several errors at once, vs debugging them one by one.  [git diff] shows exactly what changed and q exits the pager
Branch protection with no boxes checked still blocks force pushes and deleting the branch, but allows norm pushes
**GRC connection:** Detect-> remediate->verify-the full control cycle. Can't verify = error, never pass (fail-safe design). A check you've never seen fail hasn't proven anything.  GH-01 provides evidence for CM-3 (Configuration Change Control), CM-5 (Access Restrictions for Change) and SOC2 CC8.1. Protected means the audit trail can't be quietly rewritten
**Obstacle:** IndentationError on def load_catalog() (stray spaces)
An extra quote: "unterminated string literal"
catalog ["checks]", a bracket inside the quotes, causing a KeyError
The main() body wasn’t indented, causing NameError: headers is not defined (scope)
Typos caught by review: frameworks, .json instead of .join, and import requests twice with import os missing
A network drop (DNS failure, then a timeout), fixed with wsl --shutdown
The virtual environment wasn’t active after the restart; it worked only because Ubuntu has its own copies of the libraries

## Step 10: Report errors instead of crashing— 10-26-2026
**Goal** To report the error instead of simply crashing. 
**What I did:** wrapped API calls in try/except, simulated a network failure with a .invalid address, confirmed ERROR, restored the address, and confirmed PASS
**What I learned:**  try/except; RequestException catches all network errors from requests; why repo lookup stops the script while the check returns "error"
**GRC connection:** every run leaves evidence when it can't check AU-5 (Response to Audit Logging Process Failures), testing a safeguard instead of trusting it CA-2 (Control Assessment)
**Obstacle:** No obstacles experienced

## Step 11: GitHub pull request reviews— 11-02-2026
**Goal:** Add GH-02 (pull request reviews), learn the pull request workflow, and make a decision on how to handle a control I cannot fully meet as a solo developer

**What I did:** Part 1: worked on a branch (add-gh02-check) instead of on [main], Added a [print_result()] so every check prints the same, a refactor (same behavior, cleaner structure and confirmed GH-01 still passed). Wrote check_pr_reviews_required() mostly on my own. EX: no review settings-> fail, 0 approvals fail, and 1 or more-> pass. Result: GH-02 FAIL, " no review required" which was expected at this point

Part 2: first pull request: Pushed the Branch, opened a PR 1 with a What/Why/Testing/Notes description. Self-reviewed my diff on GitHub's 'Files Changed' tab and left a comment (GH-01 and GH-02 call the same API twice). Merged, deleted the branch, and pulled merge locally

Part 3: the risk decision: Had to decide on one of 3 options: turn on reviews and bypass as admin, accept the risk, or find a reviewer. Considered a second GitHub account as a reviewer and rejected it. Why? Breaks GitHub's terms and fakes separation of duties (defeating the purpose of the project). Enforced pull requests on [main] (0 approvals, no admin bypass). 

My tool caught drift: GitHub set 1 required approval automatically. GH-02 reported a PASS but it would have locked me out of merging. I fixed it to 0, and GH-02 reported FAIL with "Pull requests do not require any reviews". Wrote my first exception (exceptions.yaml EXC-001) and merged it through PR #2, the first under the new rule

**What I learned:** Branches, pull requests, reviewing a diff, merging, [git pull], cleaning up branches [.get()] vs [] vs () on a dictionary (KeyError vs TypeError). Unreachable code: lines after [return] never run, so incorrect indentation can hide a bug that only shows later. A check that does not run is a quiet but serious gap. YAML lists need a space after [-] or they silently become one long string and [review_by] (deadline) vs [reviewed_by] (person) clearly shows a letter can change the entire meaning

**GRC connection:** CM-3, the full change-control lifecycle: proposed-> reviewed-> merged, with a record. AC-5, separation of duties: why a second account would be a control override, not a control. Risk acceptance: scope, risk , justification, compensating controls, residual risk, owner, review date, remediation plan shows proper documentation inside an exception. A PASS describes configuration not whether the control works. Tested all 3 paths of GH-02 against a real system

**Obstacle:** Bracket/Parenthesis mix-ups on [protection]. GH-02 not printing because its lines were missing from main() function. Accidentally deleted code, recovered with Ctrl+Z/Timeline, GitHub auto-setting 1 approval

## Step 12: GH-03 secret scanning is enabled — 11-5-2026
**Goal:** To check whether secret scanning is enabled- leaked credentials, whether API keys, tokens or passwords, committed by accident are one of the most common causes of a real breach. Secret scanning watches for them.

**What I did:** Wrote most of GH-03 myself; reused the repo info instead of making another API call. Test failure paths with fake data

**What I learned:** gaining on my understanding of navigating nested data one level at a time. A key versus its value (`"status" vs "enabled"`). `if __name__ == "__main__":` makes functions importable and testable as well as unit testing with controlled inputs

**GRC connection:** Controls: IA-5 (Authenticator Management), SI-4 (System Monitoring), CC6.1. Missing data is ERROR, not FAIL or PASS. A check that can never pass is broken too. Failure paths must be tested, but never by weakening controls. Use fake data instead.

**Obstacle:** `"enabled"` used as a key. Leftover API text in `.get()`. Stepping down too many levels and `print_result()` lost while editing. Committed the same change on main and on the branch. Used `git log --graph` to see the split, confirmed the content matched. Kept a backup branch, then reset main to match GitHub. Working code was never committed and disappeared from the file. Recovered it with Cursor’s Timeline. Lesson: commit as soon as it works.

## Step 13: GH-04 Dependabot security updates are enabled — 11-5-2026
**Goal:** Check whether Dependabot security updates are enabled, so vulnerable dependencies get fix pull requests automatically. 

**What I did:** Wrote GH-04 from a spec, mostly from memory; caught a wrong-key bug; added "status missing->error"; enabled the dependency graph, Dependabot alerts and security updates. Tested FAIL->PASS

**What I learned:** A wrong key can make a check fail forever while appearing to be correct; why testing the pass path matters. It caught the old message. What a dependency graph and SBOM are related within code and the purposes. 

**GRC connection:** RA-5 (Vulnerability Monitoring and Scanning), SI-2 (Flaw Remediation), SI-5 (Security alerts, Advisories, and Directives), and SOC 2 CC7.1; Detect-> Remediate-> verify for a third control. Precise wording in evidence such as "security updates" and not just Dependabot

**Obstacle:** Wrong key: used "dependabot" instead of "dependabot_security_updates", so the check would have failed forever. Adding “status missing → error” makes that kind of bug visible. Updated the fail message but missed the pass message; the fake-data test for the enabled case caught it. Lesson: test every path, including one you can’t reach yet in a real scenario. Enabling Dependabot alerts required the dependency graph first. Controls have dependencies; you can’t monitor for vulnerabilities without an inventory of what you run.

## Step 14: Loop over the catalog — 11-9-2026
**Goal:**  Make the tool safer and easier to grow by having consistent error handling, one API call per piece of data, and a loop that checks the catalog each time so there are no silent skips

**What I did:** 14a- Cleanup: GH-03 reports a missing status as an error and GH-02 reads the approval count once with `.get()`

14b P1- every check now shares a `context` input. Added `fetch_branch_protection()` so branch protection is fetched once for GH-01 and GH-02 and no longer calls the API themselves

14b P2- added a `CHECKS` table that maps each ID to its functions, replaced 8 lines of code in `main()` with loop over `controls.yaml`. Now, a catalog entry reports missing code as ERROR 
Tested with real runs and a temporary GH-05 entry and removed it with `git restore`

**What I learned:** A refactor changes structure, not behavior by using the results of before and after. Fetch functions talk to the network and check functions make judgement from data and allows them to be tested with fake data
`for` loops. Each `.get()` opens one level: `context` -> `repo_info` -> `security_and_analysis`

**GRC connection:** Completeness- catalog is the source of truth, so every control you claim to check gets attempted, and gaps show as ERROR. Looping over the catalog, not the code, is like testing the full population rather than a convenient sample. 
A cleanup must not change results-comparing output caught a false PASS in GH-02 before it was committed
Fixed the duplicate call flagged in my PR#1 review comment: Observation tracked and closed.

**Obstacle:** section looked one level too high, and at a key that didn't exist. An extra line made a duplicate API call. The loop went over `CHECKS` instead of catalog, which would have quietly disabled the safety net. Unsaved files hid the GH-05 test result- turned on autosave. Copied the fetch function for GH-02 instead of reusing the shared one
function

## Step 15: Output into audit evidence — 11-10-2026
**Goal:**  Taking my whole flow from results printing to the screen and disappearing to timestamped evidence files that include a SHA-256 fingerprint to provide proof that evidence has or has not been altered supporting integrity

**What I did:** Each check’s result is added to a `results` list and added the `save_evidence()` function and first committed to a file. The file includes a UTC timestamped, SHA-256 fingerprint, frameworks, and check ID. First tested, to see the outcome worked, sha256sum -c reported OK. Then opened the evidence file, made a change to one output, from "fail" to "pass". Verified the same file again, and this time it FAILED, showing it flagged due to it being tampered. Deleted test files and a fresh, untouched run was committed. 

Note: original real runs remained unchanged throughout the process (PASS, FAIL, PASS, PASS)

**What I learned:** Evidence that cannot be verified, is just a claim. Test both directions: an untouched file should verify OK, and an altered file should FAIL. Evidence is NEVER to be edited. 

**GRC connection:** Evidence files are never edited; each run creates a new file (immutability). The fingerprint is evidence for NIST 800-53 AU-9 (Protection of Audit Information) and SI-7 (Information Integrity). 

**Obstacle:** Took time to add a python course to further improve my knowledge and to assist throughout this build. Had a scope error that I recognized as soon as it occurred, which is improvement from the last time. Corrected and rerun without issue. Filled results with fetch calls instead of starting it empty and appending inside the loop. The branch name mismatch (saved vs save), fixed with Tab completion or git branch -m

## Step 16: Multi-repo auditing and an append-only evidence ledger — 11-10-2026

**Goal:**  Audit more than one repository, and make evidence tamper-evident even against someone who can edit files.

**What I did:** 
Part 1, multiple repos:
-created `audit-target-demo`, a deliberately insecure repo with default settings
-expanded the token’s access by exactly one repo, still read-only
-replaced `REPO` with a `REPOS` list; moved per-repo work into `audit_repo()`
-added `fetch_repo_info()`, which reports a problem instead of stopping the run
-`main()` loops over the repos with `.extend()`; evidence records repositories (scope)
-results: hardened repo 1 FAIL (the accepted exception), demo repo 3 FAILs; a fake repo gave ERROR on all four checks while the run continued

Part 2, the ledger: a LinkedIn commenter pointed out that a fingerprint stored next to a file can be recomputed by anyone who can edit it
-reproduced the attack on the Step 15 design: edited evidence, recomputed the `.sha256`, and it said OK
-built `ledger.py`: append-only and hash-chained, outside the repo, written only by a dedicated `grc-collector` account using one exact command (`tee -a`), locked with `chattr +a`
-built `verify_evidence.py`: checks the chain, duplicates, each file’s fingerprint (from the file itself) and unrecorded evidence
-onboarded the Step 15 and 16 evidence after confirming it was unchanged
-reran the attack: `sha256sum` said OK, but the verifier said FAILED; direct writes and overwrites of the ledger were refused

**What I learned:** 

- I was both shocked and excited about the comment on LinkedIn. One, it shows people are paying attention. Two, reproduce that attack, remediate, and build a secure way for checks, then reply I completed it was rewarding
- Lists, `.extend()` vs `.append()`, and `elif`
- Returning two values, like `(repo_info, problem)`
- A hash chain: each entry stores the previous entry's fingerprint, so changing any line breaks every link after it


**GRC connection:** Scope: evidence says what was examined, and each result names its system
Resilience: one unreachable system doesn’t stop the audit
Hardened vs default: 1 FAIL vs 3, measured by my own tool
Least privilege applied to a change: the token gained one repo, not all (AC-6)
Ledger: AU-9(3), AU-9(4), AC-5, AC-6
Evidence is never edited, even to fix a mistake: fix forward and document the defect
The ledger proves a file hasn’t changed, not that its contents are correct
Residual risk: a full admin could remove the append-only flag; next is S3 Object Lock
Public feedback made the tool stronger: reproduced the weakness before fixing it

**Obstacle:** Part 1: `REPOS` never added (“Did you mean `REPO`?”)
-a duplicate save block
-`save_evidence(REPOS)` instead of `save_evidence(results)`
-a rename mislabeled every result with both repos; found in review, and the committed Step 16 evidence carries the defect, documented, not edited
-a broad `rm` deleted committed evidence; `git status` caught it, and `git restore` recovered it
-a branch name mismatch

Part 2:
-running `wsl --shutdown` in Ubuntu instead of PowerShell
-the `.tmp` name in `visudo`, and nano’s save prompt
-a throwaway run’s ledger line would be permanent, so the “after” test used committed evidence, restored from Git
-`.venv` missing after the restart
-Git refused to switch branches to protect uncommitted changes

## Step 17: Compliance dashboard — 11-16-2026

**Goal:** Turn the evidence unto a page people can read at a glance, in my brand colors, showing decisions next to finding and whether evidence can be trusted 

**What I did:** 17a-Added site/ to `.gitignore` since the dashboard is generated from evidence and can always be rebuilt. 
17b-Built `report.py` that finds the newest evidence file, groups results by repository, and wrote `count_statuses()` myself to count pass, fail, and error.
17c-Built the Jinja2 template `template/dashboard.html.j2, with brand colors as CSS variables, a section per repo, stat tiles and a results table
17d-Opened it from WSL with `explorer.exe "$(wslpath -w site/index.html)"`
17e.1-added exceptions on the dashboard. Added a `repository` field to EXC-001, `load_exceptions()` matches on `repository, check_id)` together, `failingresults` show an :accepted risk" pill, plus the justification and review date. FAIL counts stay the same.
17e.2-Fixed layout issues. Pills no longer split across lines, columns line up between tabes and the review date is on its own line.
17f-split `verify_evidence.py` into `verify()` (returns results) and `main()` (prints and exits), so `report.py` could reuse it, the page shows the evidence fingerprint and a status box; verified, problems, not verified, or unavailable
Tested: counts 3/1/0 and 1/3/0, EXC-001 appears only on my repos's GH-02, tampering turned the integrity box red; `git restore` brought it back to verified

**What I learned:** Jinja2: `{{ }}` prints a value; `{% for %}`, `{% if %}` and `{% elif %}` add logic; filters like `| join(", ")` and `| replace()`. Every value the template uses has to be passed in `render(...)`, or it silently shows nothing. CSS basics: variables in `:root`, `classes`, `table-layout: fixed`, `white-space: nowrap`, a tuple can be one dictionary key made of two values, and splitting logic from display makes code reusable. `try / except FileNotFoundError` for a missing ledger and autoescape protects the page from cross-site scripting (XSS)

**GRC connection:** An accepted risk is still a failing control: the dashboard labels it, doesn’t hide it, and keeps counts honest.
Exceptions need a scope, like evidence does; an unscoped exception would have wrongly excused the demo repo’s GH-02. The page shows whether its own evidence is trustworthy; when evidence is tampered with, the box warns the reader not to trust what’s below it. No ledger means “unavailable,” never “verified” (can’t verify = error, never pass). Status shown in words, not color alone, for accessibility. Generated output stays out of the repo; the evidence is the record, the page is just a view of it

**Obstacle:** `count_statuses():` keys `"passed"` vs `"pass"`, and a variable named the same as the function
the exception’s `repository` value was first a full URL, which would never match
the attach loop first created a `"fail"` key instead of storing the exception, and didn’t check the status
CSS rules placed above `:root`, and two table rules on one line
the integrity status used `"ok"` / `"failed"` instead of the template’s exact words
the new render values went into a second copy of the render block, outside main()
`groups = ...` lost its indentation. the Markdown preview in Cursor came up blank

## Step 18: Evidence storage in AWS — 11-30- 2026
**Goal:** Store evidence off my laptop, somewhere nobody can change or delete it during the retention period, not even me as the account owner.

**What I did:** AWS account setup:
learned the account uses AWS's new projects experience (each project is its own account)
decided not to activate advanced features, since it's irreversible and removes the spend limit
confirmed phishing-resistant MFA (WebAuthn) on my owner sign-in, and added a backup device
created issue #16 documenting the decision: compliance mode, 24-month retention, a 1-day test first, and OIDC. It came from LinkedIn feedback.
created a separate AWS project, grc-evidence, in us-east-2 (Ohio), isolated from CGE-P
confirmed S3 Object Lock is available in the new experience
1-day compliance test on a throwaway bucket:
a normal delete only added a delete marker
a permanent delete of the locked version was Access denied, even for me
cleanup surprise: the test file was under variable retention with an event hold, so it stayed locked past one day. The general Edit form was refused; Turn off event hold worked. Then I deleted the file and the bucket.
reviewed billing: $0 spent, $100 in credits, free plan until 2027-04-29. Decided to upgrade closer to then, with calendar reminders, and recorded the deadline in issue #16.
built the real bucket:
account regional namespace
Block Public Access on
SSE-S3
Compliance mode, fixed retention, 2 years
HTTPS-only bucket policy
tags
added aws/evidence-writer-policy.json (upload-only to evidence/, with a placeholder bucket name) and docs/aws-evidence-store.md. The PR closed #16.

**What I learned:** WORM, versioning and delete markers
governance vs compliance mode
fixed retention vs event holds, and when each fits
the account regional namespace, and why its name means keeping the bucket name out of a public repo
how the new AWS plans work: no subscription fee, a spend limit per project, and what happens if the free plan lapses
bucket policies: Deny with aws:SecureTransport
IAM policies: allow only what's needed, since everything else is denied by default

**GRC connection:** AU-9 and AU-9(2): evidence protected, on a separate system from the one producing it
SC-8 and SC-28: encryption in transit and at rest
AC-6: an upload-only policy for the collector
CM-8: tagged and documented resources
CM-3: console configuration recorded in the repo through a PR
Defaults aren't requirements: the console defaulted to Governance and an event hold
Test irreversible controls on something harmless first
Dependency risk: the free-plan deadline, documented with an owner, a date and reminders
Records lifecycle: written → protected → retention expires → disposed of
Traceability: LinkedIn feedback → issue #16 → test → build → docs → closed

**Obstacle:** the test file's event hold, from the retention type default
the Edit form refused releasing the hold
the account ID shows in the bucket name, and had to be blurred in screenshots
the docs folder was created inside aws
the .gitignore PR merged without its change; redone on a fresh branch
deleted an unmerged branch whose evidence was already in the ledger; recommitted it from the folder

## Step 19: Weekly evidence collection with GitHub Actions and OIDC — 12-01- 2026

### Goal
Get the collector running on its own every week and send the evidence straight to my locked S3 bucket, without storing any AWS keys.

### What I did
- Created the GitHub OIDC identity provider in CloudShell because the AWS console hides it on the free plan
- Created the role `grc-evidence-github`. Its trust policy only lets the main branch of this repo use it, and its inline policy can only upload to the `evidence/` folder.
- Built the workflow `.github/workflows/weekly-evidence.yml`. It runs every Monday at 13:23 UTC and I can also start it by hand.
- Stored the role ARN, the bucket name and my GitHub token as secrets because Actions logs are public
- Skipped the laptop ledger on GitHub runs since GitHub can't reach it. S3 is the record for those runs. On my laptop a missing ledger still fails.
- Made the run fail when a check returns ERROR. A FAIL doesn't fail the run because that is a real finding, not a broken collector.
- Tested everything against a test bucket with a 1 day lock, then switched to the real bucket. The first real file is locked until December 1, 2028.
- Took the test bucket back out of the role policy so it only has what it needs
- Updated `docs/aws-evidence-store.md`

### What I learned
- OIDC gives every run its own temporary credentials, so there are no keys to leak or rotate
- GitHub's token now includes the owner and repo IDs in the `sub` value. My trust policy looked right but didn't match. CloudTrail showed me the real value.
- A green run can still be wrong. Every check came back ERROR from a bad token and the run still passed. That is why the run now fails on errors.
- In Python, opening a file with "w" overwrites it without asking. Opening it with "x" refuses if the file already exists.
- Tuple unpacking, and why you read from a dict before you save the new value into it
- Git's pager, `git diff HEAD~1 -- file` and `git switch -c`

### GRC connection
- **IA-5:** No long term AWS credentials exist anywhere
- **AC-6:** The role can only upload, and only from main
- **AU-5:** A collection that can't verify a control now fails loudly instead of quietly
- **AU-9:** Evidence can't be overwritten, on my laptop or in S3
- **CA-7:** Monitoring is now continuous, every single week

The ledger is append-only, so when I found a mistake in it I documented it instead of erasing it. Lines 5 and 6 stay. That is how an audit trail is supposed to work.

### Obstacles
- The console hid the identity provider settings, so I created it in CloudShell
- A heredoc got stuck at a `>` prompt. Ctrl+C and pasting the block again fixed it.
- AssumeRole was denied because the `sub` had `@` and ID numbers in it. I found the real value in CloudTrail and updated the trust policy.
- Every check returned ERROR with a 401. The token secret had the wrong value, so I copied it again from my .env.
- `main()` was calling `save_evidence` twice. Both saves landed in the same second, so the second one overwrote the first file and the ledger got a duplicate entry. The content was identical, so nothing was lost. I fixed `main()`, switched the evidence files to "x" mode, and taught the verifier to treat a duplicate with the same fingerprint as a warning and a different fingerprint as a problem.
- I typed `git switch -fail...` instead of `git switch -c fail...` and Git read it as an option

My collector runs itself now and every file it uploads is locked for 2 years. Next Monday it runs without me!!

## Step 20: Publish the dashboard with GitHub Pages — 12-02- 2026

### Goal
Get the dashboard off my laptop and onto a public page that updates itself every week, and have it show proof that the evidence is locked.

### What I did
- Turned on GitHub Pages with GitHub Actions as the source
- Added two steps to the weekly workflow that build the dashboard and upload it after the evidence is collected
- Added a separate `deploy` job that publishes the page only after collection succeeds
- Updated the Pages actions to v5 to clear the Node.js 20 warnings
- Wrote `s3_lock_status` in `report.py`. On GitHub runs it asks S3 for the lock on the exact evidence file the dashboard shows.
- Added two new statuses to the dashboard. Locked shows in teal with the retain-until date. Lock not confirmed shows in red.
- Gave the role one read-only permission, `s3:GetObjectRetention`, on `evidence/*` only
- Gave the dashboard step the bucket name but not the GitHub token

The dashboard is live at https://cowboyqueen.github.io/grc-evidence-collector/

### What I learned
- A job that uses an environment gets a different OIDC subject. Publishing inside the collect job would have broken my AWS trust policy, so it has its own job.
- Re-run repeats an old run exactly. Run workflow starts fresh from main.
- S3 sends back a dict, and the code has to read the real answer from it. Typing the expected answer into the code would make it always say yes.
- One function gathers and another decides. Same pattern as my checks.
- Jinja filters like `|lower`, and how the template turns a status into a CSS class
- `.yml` and `.yaml` are both valid, but Git needs the exact name. Tab completion helps.

### GRC connection
- **AC-6:** The publish job has no AWS access, the collect job can't publish, and the dashboard step only gets the one secret it uses
- **AU-9:** The dashboard shows the lock S3 actually reports for that file
- **CA-7:** Results are public and refresh every week without me
- **SI-2:** Updated the Pages actions before Node.js 20 is removed

The dashboard only claims what it checked. If S3 can't confirm the lock, it says so in red. Same rule as the collector. Can't verify is never a pass.

### Obstacles
- Typed `.yaml` instead of `.yml` in `git add`, so the first commit didn't happen
- Clicked Re-run instead of Run workflow and couldn't figure out why my new steps weren't there
- Getting the S3 response right took a few tries. I kept writing the example answer instead of reading the real one.

My dashboard is live and it proves its own evidence is locked. That one is going in the portfolio!!

## Note: Missed scheduled run — 12-07-2026
The weekly run scheduled for 8:23 AM did not start on time, consistent with widely reported GitHub scheduler delays. I ran the workflow manually at 1:33 PM so weekly evidence stayed continuous. The scheduled run fired at 10:04 PM, about 13 hours 40 minutes late. Both runs passed. Lesson: scheduled automation needs its own monitoring. Next version adds a missed-run check.
