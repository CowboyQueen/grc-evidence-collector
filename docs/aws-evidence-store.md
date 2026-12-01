# AWS Evidence Store

This is where my evidence lives once it leaves my laptop. It is stored so that nobody, including me as the account owner, can change or delete it during the retention period.

## Why it exists

My laptop ledger is append-only, but a full admin on that laptop could still remove the lock and rebuild it. GitHub Actions also can't reach a ledger that only exists on my device. Storing evidence in AWS with Object Lock in compliance mode closes both gaps. The decision and its reasoning are tracked in issue #16.

## Where it lives

- **AWS project:** `grc-evidence`, a separate account from my other projects, so a problem in one can't affect the other
- **Region:** us-east-2, Ohio
- **Bucket:** prefix `grc-evidence-store`, created in the account regional namespace

The full bucket name includes the AWS account ID, so it is kept out of this public repo. It is stored as a GitHub secret instead, because Actions logs are public and secrets are hidden in them.

## Bucket settings

| Setting | Choice | Why |
|---|---|---|
| Block Public Access | All on | Evidence should never be public |
| Object Ownership | ACLs disabled | Access is controlled only by policies |
| Encryption at rest | SSE-S3 | Encrypted at no extra cost |
| Encryption in transit | HTTPS-only bucket policy | Any request that isn't encrypted is denied |
| Object Lock | Enabled, with versioning | Write once, read many. It can't be turned off for this bucket. |
| Retention mode | Compliance | Nobody can shorten or remove it. Governance mode can be bypassed. |
| Retention type | Fixed retention | Each file is locked from the moment it is uploaded. Nothing has to be released. |
| Retention period | 2 years | Matches the 24 month requirement |
| Tags | `Project`, `Purpose` | So every resource can be traced back to this project |

## Retention decision

Evidence is kept for 24 months. That assumes an annual audit, a 12 month observation period, time for the auditor to review it, and a margin for delays. This still needs to be confirmed against the actual audit schedule and any records retention policy.

## Access

The collector only gets permission to upload files into the `evidence/` folder of this bucket. It can't read, list, delete or change retention. The policy is in `aws/evidence-writer-policy.json`, with a placeholder where the bucket name goes.

GitHub Actions connects to AWS using OpenID Connect, or OIDC. Each run gets temporary credentials, so no long-term access keys are stored anywhere.

- **Identity provider:** `token.actions.githubusercontent.com`. The console hides this setting on the free plan, so I created it in CloudShell.
- **Role:** `grc-evidence-github`, with one inline policy, `EvidenceUploadOnly`
- **Trust policy:** only the `main` branch of this repo can use the role. GitHub's token now includes immutable owner and repo IDs, so the trust policy matches that exact value. I found it in CloudTrail when my first attempt was denied.

The role ARN and bucket name are stored as GitHub secrets.

## How it runs

The workflow in `.github/workflows/weekly-evidence.yml` runs every Monday at 13:23 UTC and can also be started by hand. It checks both repos, saves the evidence, and uploads the JSON file and its `.sha256` to the bucket.

- The run fails if any check can't be verified. FAIL results don't fail the run because those are real findings.
- Evidence is saved and uploaded before that check, so a failed run still leaves proof behind.
- The laptop ledger is skipped on GitHub because GitHub can't reach it. For those runs, S3 is the record.

## How it was tested

Before building the real bucket, I tested Object Lock on a throwaway bucket with a 1 day compliance lock.

- A normal delete only added a delete marker. The locked version was still there underneath.
- A permanent delete of the locked version came back **Access denied**, even for me as the owner.
- The console defaults were **Governance** mode and **variable retention with event hold**. I changed the mode but missed the retention type, so the test file stayed locked until I released the hold. The general Edit form was refused, and the dedicated **Turn off event hold** button worked.

- I tested OIDC against a second throwaway bucket with a 1 day lock before pointing it at the real one. The first real upload shows Compliance mode, fixed retention, retained until December 1, 2028.

Lesson: read every option before saving. Defaults are not always the setting your requirement needs.

## Dependencies and risks

- **The account is on the AWS free plan.** It has to be upgraded to the paid plan before **2027-04-29**. If it isn't, AWS suspends the account, and 90 days later erases it, including locked evidence.
- **Mitigation:** calendar reminders are set for early March and April 15, 2027. Evidence from laptop runs is also committed to this repo and fingerprinted in the ledger. Evidence from GitHub runs only exists in S3, so the upgrade deadline matters more now.
- **GitHub token:** the fine-grained token used by the workflow expires around January 20, 2027. If it expires, every check returns ERROR and the run fails, so it gets noticed. Renew it in early January.
- **When upgrading:** set a monthly spend limit of $20. Do not activate advanced features, because that removes the spend limit.

## Controls

| Control | How it is met |
|---|---|
| AU-9 | Audit evidence is protected from changes and deletion |
| AU-9(2) | Evidence is stored on a separate system from the one producing it |
| SC-8 | HTTPS-only access protects evidence in transit |
| SC-28 | SSE-S3 encrypts evidence at rest |
| AC-6 | The collector can only upload, nothing else | The collector can only upload, and only the main branch of this repo can use the role |
| CM-8 | Resources are tagged and documented |
| IA-5 | No long-term AWS keys exist. OIDC issues short-lived credentials per run. |
| AU-5 | The run fails when evidence can't be verified, so a broken collector gets noticed |
| AC-6 | The role trusts only the main branch of this repo |
