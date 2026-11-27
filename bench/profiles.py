"""Harness profiles: the Packages, sign-in and Submilli arm defaults of each published run, so that one
harness reproduces every run in `results/`.

- `2026-11-27` (the default): the hand-maintained Packages in `bundles/packages.bundle`, unpacked
  to `packages/`. Each Package signs in with its `signIn()` and the username and password the harness
  binds. The Submilli arm gets the `result_verify` checker (`core-result-verify.md`, bench/arms/verifiers.py)
  and the execute tool's description without its one-program paragraph (`execute/no-one-program.md`).
- `2026-11-09`: the Packages of `results/2026-11-09-test-normal`, generated from AppWorld's API docs,
  kept in `bundles/packages-2026-11-09.bundle` and unpacked to `profiles/2026-11-09/`. They read an
  access token the harness binds, and the Submilli arm's prompt says it is already signed in. No
  checker, and the execute tool's description as the server serves it.

`bench/servers.py up --profile` publishes a profile's Packages and records it in `runs/servers/profile`;
`bench/run.py` reads it there. A run's own flags (`--core-variant`, `--execute-variant`, `--no-verifiers`)
override the profile's Submilli defaults. The other arms don't depend on the profile.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@dataclass(frozen=True)
class Profile:
    name: str
    bundle: str  # the encrypted Packages, relative to the repository
    root: str  # where they are unpacked: holds `submilli.toml` and `packages/`
    sign_in: str  # "credentials": Packages sign in with signIn(); "tokens": the harness binds tokens
    interface: str  # the Submilli arm's interface prompt, in bench/prompts/
    core: str | None  # the Submilli arm's default prompt core; None: harness.CORE
    execute_variant: str | None  # the Submilli arm's default execute description variant
    verifiers: tuple[str, ...]  # the Submilli arm's default verifier tools
    helpers: tuple[str, ...]  # Packages besides the apps' that the Blueprint grants
    readonly_blueprint: bool  # whether servers.py registers `appworld-readonly` (result_verify)


PROFILES = {
    "2026-11-27": Profile(
        name="2026-11-27", bundle="bundles/packages.bundle", root=ROOT, sign_in="credentials",
        interface="submilli.md", core="core-result-verify.md", execute_variant="no-one-program",
        verifiers=("result_verify",), helpers=("@submilli/csv",), readonly_blueprint=True),
    "2026-11-09": Profile(
        name="2026-11-09", bundle="bundles/packages-2026-11-09.bundle",
        root=os.path.join(ROOT, "profiles", "2026-11-09"), sign_in="tokens",
        interface="submilli-2026-11-09.md", core=None, execute_variant=None, verifiers=(), helpers=(),
        readonly_blueprint=False),
}
DEFAULT = "2026-11-27"
STATE = os.path.join(ROOT, "runs", "servers", "profile")


def get(name: str | None = None) -> Profile:
    return PROFILES[name or DEFAULT]


def serving() -> Profile:
    """The profile the running servers published, as `servers.py up` recorded it."""
    if os.path.exists(STATE):
        with open(STATE) as file:
            return get(file.read().strip())
    return get()


def ensure_unpacked(profile: Profile) -> None:
    """Unpacks a profile's Packages into its root, if they aren't there yet."""
    if os.path.exists(os.path.join(profile.root, "packages", "supervisor", "src", "lib.ts")):
        return
    from appworld.common.constants import PASSWORD, SALT
    from appworld.common.crypto import unpack_bundle
    os.makedirs(profile.root, exist_ok=True)
    paths = unpack_bundle(os.path.join(ROOT, profile.bundle), profile.root, PASSWORD, SALT)
    print(f"Unpacked {len(paths)} files from {profile.bundle} into {os.path.relpath(profile.root, ROOT) or '.'}")
