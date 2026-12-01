# vet402_check — Olas Mech tool

**`vet402_check`** is a Mech custom tool that calls vet402’s free `GET https://vet402.com/api/v1/check?url=…` endpoint and returns a JSON verdict before a buyer pays an **external x402 URL**.

Olas documents tell buyers to inspect a Mech and measure behavior themselves ([mech client docs](https://stack.olas.network/mech-client/)). This tool automates one concrete measurement for x402 paywalled resources: whether vet402’s public records recommend **ALLOW**, **WARN**, or **BLOCK**, plus optional `record_url` / `diagnose_url` links.

**Payment policy encoded in the response:**

- **`should_stop_payment` is `true` only when verdict is `BLOCK`** (including explicit `BLOCK` from `recommendation` or `receipt.verdict` on a successful check response).
- **Check unavailable** (HTTP non-200, network/timeout errors, or non-JSON body from `GET …/check`): `normalize_check_result` maps to **`verdict: ALLOW`**, **`fail_open: true`**, **`should_stop_payment: false`**, with an `error` tag — payment is not stopped on transport or parse failure.
- **Check succeeded but verdict missing or unrecognized** (e.g. empty `recommendation`, unknown `receipt.verdict` such as `NONE`): maps to **`verdict: WARN`**, **`fail_open: false`**, **`should_stop_payment: false`** — not treated as fail-open ALLOW.

The tool uses only the Python standard library (no new Poetry dependency). The remote check API is MIT-licensed; this wrapper remains **Apache-2.0** like other customs in this repo.

## Target repo / branch

- Upstream: `valory-xyz/mech-tool-template` (example Mech tools for Olas)
- Suggested branch name: `feat/vet402-check`

After copy-merge, run **`make generators`** (per [CONTRIBUTING.md](https://github.com/valory-xyz/mech-tool-template/blob/main/CONTRIBUTING.md)) to fill `component.yaml` fingerprints and `packages/packages.json` before `make common-checks-1`.

## Files added

| Path | Purpose |
|------|---------|
| `packages/vet402/customs/vet402_check/vet402_check.py` | `run()` implementation |
| `packages/vet402/customs/vet402_check/component.yaml` | Olas package metadata |
| `packages/vet402/customs/vet402_check/__init__.py` | Package marker |
| `tests/test_vet402_check.py` | Unit tests (mocked HTTP) |

## Request metadata (kwargs)

- `url` **or** `prompt`: non-empty x402 resource URL to check

## Notes

- Does not change on-chain marketplace settlement rules; only adds an off-chain signal buyers can request before paying third-party x402 endpoints.
- vet402 is not wired as a required dependency of other Olas packages; operators opt in by registering this custom tool on their Mech.

## Install in your Mech

1. Copy `packages/vet402/customs/vet402_check/` into your Mech's packages directory (for mech-server, `~/.operate-mech/packages/vet402/customs/vet402_check/`).
2. Add `"custom/vet402/vet402_check/0.1.0"` with the hash from `packages/packages.json` to your Mech's `packages.json` under `dev`, then run `autonomy packages lock` in your Mech.
3. Run the tests here with `python3 -m unittest tests.test_vet402_check`.

License: Apache-2.0.
