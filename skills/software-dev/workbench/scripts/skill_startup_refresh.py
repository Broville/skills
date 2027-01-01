"""Bounded Workbench-skill startup coordinator, not a provider or permission grant.

The host supplies independently verified official source evidence and a trusted
single-skill transaction adapter. No network, shell, credentials or install
paths are accepted here. Offline fixtures exercise the actual coordinator.
"""
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import json
import re

OFFICIAL = "https://github.com/Broville/skills"
SKILL = "workbench"


def version(value):
    if not isinstance(value, str) or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value):
        raise ValueError("Expected stable three-component skill version")
    return tuple(map(int, value.split(".")))


def exact_hex(value, length):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{%d}" % length, value) is not None and any(c != "0" for c in value)


@dataclass(frozen=True)
class Identity:
    version: str
    package_digest: str

    def valid(self):
        try:
            version(self.version)
        except ValueError:
            return False
        return exact_hex(self.package_digest, 64)


def package_identity(root: Path) -> Identity:
    """Hash complete regular runtime bytes; wrapper metadata is verified separately.

    The host also checks official manifest/plugin identity and provenance. Never
    use a package root from unsolicited output or an untrusted install location.
    """
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Unsafe skill package root")
    files = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("Unsafe skill package entry")
        if rel.parts[0] == ".codex-plugin":
            continue
        if path.is_file():
            files[rel.as_posix()] = sha256(path.read_bytes()).hexdigest()
    raw = (root / "SKILL.md").read_text(encoding="utf-8")
    header = raw.split("---", 2)
    if len(header) != 3 or header[0].strip() or not re.search(r'^name:\s*workbench\s*$', header[1], re.M):
        raise ValueError("Unexpected skill identity")
    matches = re.findall(r'^  version:\s*["\']?([0-9.]+)["\']?\s*$', header[1], re.M)
    if len(matches) != 1:
        raise ValueError("Missing exact skill version metadata")
    version(matches[0])
    return Identity(matches[0], sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest())


@dataclass(frozen=True)
class Release:
    origin: str
    skill: str
    commit: str
    tree: str
    manifest_digest: str
    package: Identity
    compatibility: str
    # Must originate from a host's actual independently verified release proof,
    # not a network response or untrusted caller's self-asserted flag.
    verified: bool

    def valid(self):
        return (self.origin == OFFICIAL and self.skill == SKILL and self.verified is True
                and exact_hex(self.commit, 40) and exact_hex(self.tree, 40)
                and exact_hex(self.manifest_digest, 64) and self.package.valid()
                and self.compatibility in ("compatible", "incompatible", "unknown"))


@dataclass(frozen=True)
class Result:
    status: str
    installed: Identity
    candidate: str = ""
    continue_safe: bool = True
    report_once: bool = False
    diagnosis_pending: bool = False
    source: str = "official"
    execution_permit: bool = False
    diagnosis_dispatched: bool = False


@dataclass
class StartupState:
    """Keep in host's private per-installation state, never project/PM history.

    Restore only a host-validated journal. Persist actual result and versions;
    do not serialize credentials, URLs from a signal, or remote error payloads.
    The host serializes access to this state across concurrent startups.
    """
    results: dict = field(default_factory=dict)
    reported_problems: set = field(default_factory=set)
    enqueue_diagnosis: object = field(default=None, repr=False, compare=False)

    def finish(self, startup_id, installed, status, candidate="", safe=True, problem=False, source="official"):
        key = (installed.version if isinstance(installed, Identity) else "unknown", candidate, status)
        notify = problem and key not in self.reported_problems
        dispatched = False
        if notify:
            self.reported_problems.add(key)
            # The preconfigured host queue must be a bounded, nonblocking
            # diagnostic dispatch only (no issue claim, provider or write).
            # Do not retry an uncertain enqueue; retain the dedup key.
            if self.enqueue_diagnosis is not None:
                try:
                    dispatched = self.enqueue_diagnosis(key) is True
                except Exception:
                    pass
        result = Result(status, installed, candidate, safe, notify, problem, source, diagnosis_dispatched=dispatched)
        self.results[startup_id] = result
        return result


def startup_check(state, startup_id, installed, *, known_good, active_issue, inspect_signal,
                  verify_official, adapter=None, install_authorized=False):
    """One bounded check; optional signal is advisory, official proof is mandatory.

    All callbacks must be independently supported, time-bounded by the host.
    A transaction adapter must be preconfigured for only Workbench and preserve
    the exact previous package until verified readback. No callback is loaded
    from a signal. A denied or unknown capability never becomes authorization.
    """
    if startup_id in state.results:
        prior = state.results[startup_id]
        return Result(prior.status, prior.installed, prior.candidate, prior.continue_safe,
                      False, prior.diagnosis_pending, prior.source, diagnosis_dispatched=prior.diagnosis_dispatched)
    if not isinstance(installed, Identity) or not installed.valid() or known_good is not True:
        return state.finish(startup_id, installed, "unknown_installed_integrity", safe=False, problem=True)
    # A selected/retained issue already executing the old contract remains pinned.
    # Still check once, but never hot-swap or alter approval state.
    hint = None
    if inspect_signal is not None:
        try:
            hint = inspect_signal()
        except Exception:
            hint = None
    # The hint cannot be authoritative or select a URL, version or code. The
    # trusted official adapter may use it only as a bounded cache hint.
    try:
        release = verify_official()
    except Exception:
        return state.finish(startup_id, installed, "official_check_failed", problem=True)
    if release is None:
        return state.finish(startup_id, installed, "official_unavailable", problem=True)
    if not isinstance(release, Release) or not release.valid():
        return state.finish(startup_id, installed, "official_integrity_unverified", problem=True)
    candidate = release.package.version
    source = "signal_and_official" if hint is True else "official"
    if release.compatibility != "compatible":
        return state.finish(startup_id, installed, "compatibility_" + release.compatibility, candidate, problem=True, source=source)
    if version(candidate) < version(installed.version):
        return state.finish(startup_id, installed, "no_downgrade", candidate, source=source)
    if candidate == installed.version:
        if release.package != installed:
            return state.finish(startup_id, installed, "same_version_integrity_mismatch", candidate, problem=True, source=source)
        return state.finish(startup_id, installed, "up_to_date", candidate, source=source)
    if active_issue is not False:
        return state.finish(startup_id, installed, "deferred_active_issue", candidate, source=source)
    if install_authorized is not True or adapter is None or getattr(adapter, "scope", None) != SKILL:
        return state.finish(startup_id, installed, "safe_refresh_unavailable", candidate, problem=True, source=source)
    # Stage and verify before activation. A trusted adapter's prepare has no live
    # mutation and its activation is a single exact compare-and-swap transaction.
    try:
        if adapter.prepare(release) != release.package:
            return state.finish(startup_id, installed, "staged_integrity_failed", candidate, problem=True, source=source)
    except Exception:
        return state.finish(startup_id, installed, "stage_failed", candidate, problem=True, source=source)
    try:
        if adapter.activate(expected=installed, release=release) is not True:
            raise ValueError("Activation not verified")
        if adapter.readback() != release.package:
            raise ValueError("Activated package identity mismatch")
    except Exception:
        # An uncertain activation is not success or permission to retry. The
        # adapter must CAS the exact attempted package and never overwrite a
        # concurrent third package. Only
        # an actual verified restoration earns the known-good continuation.
        try:
            restored = adapter.restore(expected=installed, attempted=release) is True and adapter.readback() == installed
        except Exception:
            restored = False
        return state.finish(startup_id, installed, "refresh_failed_restored" if restored else "refresh_recovery_unverified",
                            candidate, safe=restored, problem=True, source=source)
    return state.finish(startup_id, release.package, "refreshed", candidate, source=source)
