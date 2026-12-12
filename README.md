# Keychain for NeoCloud

Keychain is a small Svelte and Vite app on the shared Fleet UI Kit (`uikit-lit`). It opens in a Fleet window and checks the node for credential access. If the check fails, Retry starts a fresh check. The current NeoCloud release reports that credential access is unavailable until an operator installs a host credential adapter and the owner authorizes it.

The window also carries the approved card's journey for a provider that reports credential access (`readiness: "ready"`, `credential_access: true` and the operations it offers in `capabilities`: `list`, `reveal`, `add`, `delete`): All Items and the accounts in use with counts, the item list with search, add, an item's detail and a password shown only when the person presses Show. Each control appears only when the provider offers its operation. The browser acceptance proves it against a fixture provider; the live wiring is tracked in [NEOC-616](https://flying-dice.atlassian.net/browse/NEOC-616).

The preview serves two read-only endpoints. `GET /apps/keychain/api/health` reports app health and partial readiness. `GET /apps/keychain/api/capabilities` reports the unavailable credential capability and its reason. Credential metadata and operations require the host adapter and owner authorization. The app requests `neocloud:http` and `kv://apps/registry` for its catalog entry.

## Verification and releases

Use Node 22. `npm run build` builds the pinned Fleet UI Kit and writes the window, its stylesheet and `notices.txt` to `app/public` (generated, not committed). The source and sealed archives include those files.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
python3 -I scripts/check_links.py requirements
python3 -m unittest discover -s tests
python3 scripts/package_release.py v0.1.0-fleet.1 dist
python3 scripts/package_sealed.py v0.1.0-fleet.1 dist --neoc /path/to/neoc
```

The sealed build uses the published Linux neoc v0.4.0-alpha.2 CLI. Install the archive from GitHub on a scratch NeoCloud node before registering it in the shared catalog.

[Requirements](requirements/index.md) · [Approved OS 27 design and verification](requirements/designs/approved.md) · [GitHub releases](https://github.com/flying-dice/neocloud-keychain/releases)
