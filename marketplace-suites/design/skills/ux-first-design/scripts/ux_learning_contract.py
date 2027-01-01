"""Read-only exact Git diff preflight for future bounded UX lesson maintenance.

No remote calls, writes, credential handling or permissions are provided here.
A successful result is an audit receipt, never an execution permit.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

SKILL = "skills/software-dev/ux-first-design"
GENERATED = "marketplace-suites/design/skills/ux-first-design"
LESSONS = SKILL + "/references/learned-principles.md"
SKILL_MD = SKILL + "/SKILL.md"
SKILL_PLUGIN = SKILL + "/.codex-plugin/plugin.json"
CATEGORY = "skills/software-dev/.codex-plugin/plugin.json"
DOMAIN = "scripts/domain_suites.py"
SUITE_PLUGINS = ("marketplace-suites/design/.codex-plugin/plugin.json", "marketplace-suites/design/plugin.json")
ALLOWED = {LESSONS, SKILL_MD, SKILL_PLUGIN, CATEGORY, DOMAIN, *SUITE_PLUGINS,
           *(GENERATED + p[len(SKILL):] for p in (LESSONS, SKILL_MD, SKILL_PLUGIN))}
SOURCES = {"skill_use", "pm_approved", "pm_changes_requested"}
SHA = re.compile(r"[a-f0-9]{40}\Z")
DIGEST = re.compile(r"[a-f0-9]{64}\Z")


class Refused(ValueError):
    pass


def normalize(s):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", s).casefold()))


def check_lesson(lesson, historical, *, transferable, privacy_reviewed):
    if not (transferable is True and privacy_reviewed is True):
        raise Refused("Actual project-neutral and public-safe review required")
    if not isinstance(lesson, str) or not 24 <= len(lesson) <= 320 or not lesson.isprintable() or lesson != lesson.strip():
        raise Refused("One bounded plain-text transferable lesson required")
    if re.search(r"https?://|www\.|@|<|>|[\\/]|(?:\d{1,3}\.){3}\d{1,3}|\b(?:secret|token|password|credential)\s*[:=]|\b[a-f0-9]{16,}\b|\b[A-Z]{3}-\d{4}\b", lesson, re.I):
        raise Refused("Private-looking or unsafe content; retain proposal locally")
    words = normalize(lesson)
    if not words or words in normalize(historical):
        raise Refused("Duplicate existing lesson")
    return lesson


def git(repo, *args):
    try:
        return subprocess.check_output(["git", "-C", str(repo), *args], stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        raise Refused("Exact local Git source unavailable") from None


def blob(repo, rev, path):
    mode = git(repo, "ls-tree", rev, "--", path).decode().split(" ", 1)[0]
    if mode not in ("100644", "100755"):
        raise Refused("Missing or nonregular tracked source")
    return git(repo, "show", f"{rev}:{path}")


def bump(value):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", value)
    if not match:
        raise Refused("Expected ordinary semantic patch version")
    return f"{match[1]}.{match[2]}.{int(match[3])+1}"


def version_only(old, new, *, domain=False):
    # Exact one field patch increment; the rest of the bytes stay identical.
    text = old.decode()
    regex = (r'(Suite\("design",[^\n]*?version=")(\d+\.\d+\.\d+)(")' if domain
             else r'(?m)(^\s*"?version"?\s*:\s*")(\d+\.\d+\.\d+)(")')
    matches = list(re.finditer(regex, text))
    if len(matches) != 1:
        raise Refused("Ambiguous version field")
    m = matches[0]
    expected = text[:m.start(2)] + bump(m.group(2)) + text[m.end(2):]
    if new != expected.encode():
        raise Refused("Only one necessary patch version change is allowed")
    return bump(m.group(2))


def inspect_candidate(repo, receipt):
    needed = {"repository", "base", "observed_main", "candidate", "tree", "validation_tree",
              "checks_passed", "source_kind", "evidence_digest", "lesson", "transferable",
              "privacy_reviewed", "semantic_deduplicated", "product_verified",
              "initial_policy_approved", "provider_scope_verified", "protected_automation_verified",
              "shared_coordination_verified"}
    if set(receipt) != needed or receipt["repository"] != "Broville/skills":
        raise Refused("Exact narrow typed repository receipt required")
    for key in ("base", "observed_main", "candidate", "tree", "validation_tree"):
        if not isinstance(receipt[key], str) or not SHA.fullmatch(receipt[key]):
            raise Refused("Exact Git object identities required")
    base, candidate, tree = (receipt[k] for k in ("base", "candidate", "tree"))
    if receipt["observed_main"] != base or git(repo, "rev-parse", f"{candidate}^{{tree}}").decode().strip() != tree:
        raise Refused("Concurrent main change or candidate tree mismatch")
    parents = git(repo, "show", "-s", "--format=%P", candidate).decode().split()
    if parents != [base]:
        raise Refused("Exact single parent and isolated current branch required")
    if receipt["checks_passed"] is not True or receipt["validation_tree"] != tree:
        raise Refused("Actual exact automatic validation required")
    if receipt["source_kind"] not in SOURCES or not isinstance(receipt["evidence_digest"], str) or not DIGEST.fullmatch(receipt["evidence_digest"]):
        raise Refused("Private evidence digest and authorized source kind required")
    if receipt["semantic_deduplicated"] is not True:
        raise Refused("Actual semantic deduplication required")
    rows = git(repo, "diff", "--name-status", "--no-renames", base, candidate, "--").decode().splitlines()
    paths = set()
    for row in rows:
        fields = row.split("\t")
        if len(fields) != 2 or fields[0] != "M" or fields[1] not in ALLOWED or fields[1] in paths:
            raise Refused("Unexpected, renamed, deleted or unrelated source path")
        paths.add(fields[1])
    if paths != ALLOWED:
        raise Refused("Missing exact required canonical/generated version scope")
    old_lesson = blob(repo, base, LESSONS)
    history = "\n".join(blob(repo, base, path).decode() for path in (LESSONS, SKILL_MD))
    # Full reference semantic/privacy review is a separate required observation.
    lesson = check_lesson(receipt["lesson"], history, transferable=receipt["transferable"], privacy_reviewed=receipt["privacy_reviewed"])
    expected = old_lesson + ("\n- " + lesson + "\n").encode()
    if blob(repo, candidate, LESSONS) != expected:
        raise Refused("Prior guidance changed or appended content differs")
    skill_version = version_only(blob(repo, base, SKILL_MD), blob(repo, candidate, SKILL_MD))
    if version_only(blob(repo, base, SKILL_PLUGIN), blob(repo, candidate, SKILL_PLUGIN)) != skill_version:
        raise Refused("Canonical skill version mismatch")
    version_only(blob(repo, base, CATEGORY), blob(repo, candidate, CATEGORY))
    suite_version = version_only(blob(repo, base, DOMAIN), blob(repo, candidate, DOMAIN), domain=True)
    for path in SUITE_PLUGINS:
        if version_only(blob(repo, base, path), blob(repo, candidate, path)) != suite_version:
            raise Refused("Generated suite version mismatch")
    for path in (LESSONS, SKILL_MD, SKILL_PLUGIN):
        if blob(repo, candidate, path) != blob(repo, candidate, GENERATED + path[len(SKILL):]):
            raise Refused("Canonical/generated bytes differ")
    if git(repo, "diff", "--summary", base, candidate, "--").strip():
        raise Refused("Mode or topology change outside bounded lesson")
    active = all(receipt[k] is True for k in ("product_verified", "initial_policy_approved",
                 "provider_scope_verified", "protected_automation_verified", "shared_coordination_verified"))
    return {"status": "prepared_for_independently_authorized_adapter" if active else "local_proposal_only",
            "execution_permit": False, "candidate": candidate, "tree": tree, "base": base,
            "version": skill_version, "paths": sorted(paths),
            "lesson_digest": hashlib.sha256(lesson.encode()).hexdigest(),
            "evidence_digest": receipt["evidence_digest"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo-root", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    a = p.parse_args()
    try:
        print(json.dumps(inspect_candidate(a.repo_root.resolve(), json.loads(a.receipt.read_text())), sort_keys=True))
    except (Refused, OSError, ValueError, UnicodeError, TypeError):
        # Avoid printing unreviewed private proposal content or credentials.
        p.exit(1, "UX maintenance preflight refused; preserve local proposal and inspect exact scope privately.\n")


if __name__ == "__main__":
    main()
