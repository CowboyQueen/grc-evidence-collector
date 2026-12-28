"""GRC Evidence Collector: Checks GitHub settings and maps results to controls."""
import hashlib
import json
import os
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError
import requests
import yaml

from ledger import append_to_ledger

REPOS = [
    "CowboyQueen/grc-evidence-collector",
    "CowboyQueen/audit-target-demo",
]
API = "https://api.github.com"
def load_token():
    """Get the token from environment, or from the .env file."""
    token = os.getenv("GITHUB_TOKEN")
    if not token and os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                if line.startswith("GITHUB_TOKEN="):
                    token = line.strip().split("=", 1)[1]
    if not token:
        raise SystemExit("GITHUB_TOKEN not found. Add it to your .env file.")
    return token


def load_catalog():
    """read controls.yaml and return each check, looked up by its id."""
    with open("controls.yaml") as f:
        catalog = yaml.safe_load(f)
        return {check["id"]: check for check in catalog["checks"]}

def fetch_repo_info(headers, repo):
    """Fetch a repository's settings. Returns (repo_info, problem)."""
    try:
        response = requests.get(f"{API}/repos/{repo}", headers=headers, timeout=30)
    except requests.RequestException as exc:
        return None, type(exc).__name__
    if response.status_code != 200:
        return None, f"status {response.status_code}"
    return response.json(), None

def fetch_branch_protection(headers, repo, branch):
    """Fetch branch protection once, for every check that needs it."""
    url = f"{API}/repos/{repo}/branches/{branch}/protection"
    try:
        response = requests.get(url, headers=headers, timeout=30)
    except requests.RequestException as exc:
        return {"error": type(exc).__name__}
    if response.status_code == 404:
        return {"protected": False}
    if response.status_code != 200:
        return {"error": f"status {response.status_code}"}
    return {"protected": True, "rules": response.json()}
    
def check_branch_protected(context):
    """GH-01: Is the default branch protected?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    protection = context["protection"]
    branch = context["branch"]
    if "error" in protection:
        return "error", f"Could not read branch protection ({protection['error']}); could not verify."
    if protection["protected"]:
        return "pass", f"Branch '{branch}' has protection rules."
    return "fail", f"Branch '{branch}' has no protection rules."


def check_pr_reviews_required(context):
    """GH-02: Do pull requests need at least one approving review?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    protection = context["protection"]
    if "error" in protection:
        return "error", f"Could not read branch protection ({protection['error']}); could not verify."
    if not protection["protected"]:
        return "fail", "No branch protection, so reviews are not required."
    reviews = protection["rules"].get("required_pull_request_reviews")
    if not reviews:
        return "fail", "No review required."
    count = reviews.get("required_approving_review_count", 0)
    if count == 0:
        return "fail", "Pull requests do not require any reviews."
    return "pass", f"{count} approving review(s) required before merging."


def check_secret_scanning(context):
    """GH-03: Is secret scanning enabled?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    repo_info = context["repo_info"]
    section = repo_info.get("security_and_analysis")
    if section is None:
        return "error", "Secret scanning settings not visible to this token; could not verify."
    scanning = section.get("secret_scanning", {})
    status = scanning.get("status")
    if status is None:
        return "error", "Secret scanning status not reported; could not verify."
    if status == "enabled":
        return "pass", "Secret scanning is enabled."
    return "fail", f"Secret scanning is {status}."


def check_dependabot(context):
    """GH-04: Are Dependabot security updates enabled?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    repo_info = context["repo_info"]
    section = repo_info.get("security_and_analysis")
    if section is None:
        return "error", "Security settings not visible to this token; could not verify."
    dependabot = section.get("dependabot_security_updates", {})
    status = dependabot.get("status")
    if status is None:
        return "error", "Dependabot security updates status not reported; could not verify."
    if status == "enabled":
        return "pass", "Dependabot security updates are enabled."
    return "fail", f"Dependabot security updates are {status}."


CHECKS = {
    "GH-01": check_branch_protected,
    "GH-02": check_pr_reviews_required,
    "GH-03": check_secret_scanning,
    "GH-04": check_dependabot,
}

def aws_error(exc):
    """A short reason for an AWS failure, without account details."""
    if isinstance(exc, ClientError):
        return exc.response["Error"]["Code"]
    return type(exc).__name__


def check_root_mfa(session):
    """AWS-01: Does the root user have MFA turned on?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    try:
        summary = session.client("iam").get_account_summary()["SummaryMap"]
    except (BotoCoreError, ClientError) as exc:
        return "error", f"Could not read the account summary ({aws_error(exc)}); could not verify."
    if summary.get("AccountMFAEnabled") == 1:
        return "pass", "The root user has MFA enabled."
    return "fail", "The root user does not have MFA enabled."

def check_cloudtrail_logging(session):
    """AWS-02: Is CloudTrail logging?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    try:
        cloudtrail = session.client("cloudtrail")
        trails = cloudtrail.describe_trails()["trailList"]
        if not trails:
            return "fail", "No CloudTrail is set up."
        logging_count = 0
        for trail in trails:
            trail_status = cloudtrail.get_trail_status(Name=trail["TrailARN"])
            if trail_status["IsLogging"]:
                logging_count += 1
    except (BotoCoreError, ClientError) as exc:
        return "error", f"Could not read CloudTrail status ({aws_error(exc)}); could not verify."
    if logging_count > 0:
        return "pass", f"{logging_count} of {len(trails)} trail(s) logging."
    return "fail", f"{len(trails)} trail(s) found, but none are logging."

def check_s3_public_access_block(session):
    """AWS-03: Is S3 public access blocked for the whole account?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    try:
        account_id = session.client("sts").get_caller_identity()["Account"]
        config = session.client("s3control").get_public_access_block(AccountId=account_id)["PublicAccessBlockConfiguration"]
    except (BotoCoreError, ClientError) as exc:
        if aws_error(exc) == "NoSuchPublicAccessBlockConfiguration":
            return "fail", "No account-level S3 public access block is set."
        return "error", f"Could not read the S3 public access block ({aws_error(exc)}); could not verify."
    settings = ["BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets"]
    off = [name for name in settings if not config.get(name)]
    if not off:
        return "pass", "All four S3 public access block settings are on for the account."
    return "fail", f"These S3 public access block settings are off: {', '.join(off)}."

def check_config_recording(session):
    """AWS-04: Is AWS Config recording?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    try:
        recorders = session.client("config").describe_configuration_recorder_status()["ConfigurationRecordersStatus"]
    except (BotoCoreError, ClientError) as exc:
        return "error", f"Could not read AWS Config status ({aws_error(exc)}); could not verify."
    if not recorders:
        return "fail", "No AWS Config recorder is set up."
    if any(r.get("recording") for r in recorders):
        return "pass", "AWS Config is recording."
    return "fail", "An AWS Config recorder exists but is not recording."

def check_guardduty_enabled(session):
    """AWS-05: Is GuardDuty enabled?

    Returns (status, detail). Status is "pass", "fail", or "error".
    """
    try:
        guardduty = session.client("guardduty")
        detector_ids = guardduty.list_detectors()["DetectorIds"]
        if not detector_ids:
            return "fail", "GuardDuty has not been turned on in this region."
        status = guardduty.get_detector(DetectorId=detector_ids[0])["Status"]
    except (BotoCoreError, ClientError) as exc:
        return "error", f"Could not read GuardDuty status ({aws_error(exc)}); could not verify."
    if status == "ENABLED":
        return "pass", "GuardDuty is enabled."
    return "fail", f"GuardDuty is {status}."

AWS_CHECKS = {
    "AWS-01": check_root_mfa,
    "AWS-02": check_cloudtrail_logging,
    "AWS-03": check_s3_public_access_block,
    "AWS-04": check_config_recording,
    "AWS-05": check_guardduty_enabled,
}


def audit_aws(catalog):
    """Run every AWS check once for the account and return the results."""
    print("\n=== AWS account ===")
    session = boto3.Session()
    results = []
    for check_id, check in catalog.items():
        if check.get("platform") != "aws":
            continue
        check_function = AWS_CHECKS.get(check_id)
        if check_function is None:
            status, detail = "error", "No code exists for this check; could not verify."
        else:
            status, detail = check_function(session)
        print_result(check_id, catalog, status, detail)
        results.append({
            "repository": "AWS account",
            "check_id": check_id,
            "title": check["title"],
            "status": status,
            "detail": detail,
            "frameworks": check["frameworks"],
        })
    return results

def save_evidence(results):
    """Write results to a timestamped JSON file, with a SHA-256 hash file beside it."""
    collected_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    evidence = {
        "repositories": REPOS,
        "collected_at": collected_at,
        "collector_version": "0.1",
        "results": results,
    }
    body = json.dumps(evidence, indent=2, sort_keys=True)
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()

    os.makedirs("evidence", exist_ok=True)
    stamp = collected_at.replace(":", "").replace("-", "")
    filename = f"evidence_{stamp}.json"
    with open(f"evidence/{filename}", "x") as f:
        f.write(body)
    with open(f"evidence/{filename}.sha256", "x") as f:
        f.write(f"{digest}  {filename}\n")
    if os.getenv("GITHUB_ACTIONS") == "true":
        print("Running on GitHub Actions: laptop ledger skipped; evidence goes to S3.")
    else:
        append_to_ledger(filename, digest, collected_at)
    return filename, digest


def upload_evidence(filename):
    """Upload an evidence file and its .sha256 to the evidence bucket, if one is configured."""
    bucket = os.getenv("EVIDENCE_BUCKET")
    if not bucket:
        if os.getenv("GITHUB_ACTIONS") == "true":
            raise SystemExit("EVIDENCE_BUCKET is not set on GitHub Actions; evidence would be lost.")
        print("EVIDENCE_BUCKET not set: evidence kept locally only.")
        return
    s3 = boto3.client("s3")
    for name in (filename, f"{filename}.sha256"):
        s3.upload_file(
            f"evidence/{name}",
            bucket,
            f"evidence/{name}",
            ExtraArgs={"ChecksumAlgorithm": "SHA256"},
        )
        print(f"Uploaded {name} to S3.")


def print_result(check_id, catalog, status, detail):
    """Print one check result with its mapped controls."""
    check = catalog[check_id]
    frameworks = check["frameworks"]
    controls = ", ".join(frameworks["nist_800_53"] + frameworks["soc2"])
    print(f"[{status.upper()}] {check_id} {check['title']}")
    print(f"       {detail}")
    print(f"       Controls: {controls}")

def audit_repo(headers, catalog, repo):
    """Run every catalog check against one repository and return its results."""
    print(f"\n=== {repo} ===")
    repo_info, problem = fetch_repo_info(headers, repo)
    context = None
    if problem is None:
        branch = repo_info["default_branch"]
        context = {
            "repo_info": repo_info,
            "branch": branch,
            "protection": fetch_branch_protection(headers, repo, branch),
        }

    results = []
    for check_id, check in catalog.items():
        if check.get("platform") != "github":
            continue
        check_function = CHECKS.get(check_id)
        if context is None:
            status, detail = "error", f"Could not read repository ({problem}); could not verify."
        elif check_function is None:
            status, detail = "error", "No code exists for this check; could not verify."
        else:
            status, detail = check_function(context)
        print_result(check_id, catalog, status, detail)
        results.append({
            "repository": repo,
            "check_id": check_id,
            "title": catalog[check_id]["title"],
            "status": status,
            "detail": detail,
            "frameworks": catalog[check_id]["frameworks"],
        })
    return results

def main():
    headers = {
        "Authorization": f"Bearer {load_token()}",
        "Accept": "application/vnd.github+json",
    }
    catalog = load_catalog()

    results = []
    for repo in REPOS: 
        results.extend(audit_repo(headers, catalog, repo))

    results.extend(audit_aws(catalog))

    filename, digest = save_evidence(results)
    upload_evidence(filename)
    print(f"\nEvidence saved: evidence/{filename}")
    print(f"SHA-256: {digest}")

    errors = [r for r in results if r["status"] == "error"]
    if errors:
        raise SystemExit(f"{len(errors)} check(s) could not be verified; see the ERROR results above.")

if __name__ == "__main__":
    main()
    
