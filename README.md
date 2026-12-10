# Keychain for NeoCloud

Keychain opens in a Fleet UIKit window and checks the node for credential access. If the check fails, Retry starts a fresh check. The current NeoCloud release reports that credential access is unavailable until an operator installs a host credential adapter and the owner authorizes it.

The preview serves two read-only endpoints. `GET /apps/keychain/api/health` reports app health and partial readiness. `GET /apps/keychain/api/capabilities` reports the unavailable credential capability and its reason. Credential metadata and operations require the host adapter and owner authorization. The app requests `neocloud:http` and `kv://apps/registry` for its catalog entry.

## Verification and releases

Use Node 22 to regenerate the pinned Fleet UIKit module and notices from the lockfile. The source and sealed archives include those generated files.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
git diff --exit-code -- app/public/uikit.js app/public/uikit-notices.txt
python3 -I scripts/check_links.py requirements
python3 -m unittest discover -s tests
node --check app/public/app.js
python3 scripts/package_release.py v0.1.0-fleet.1 dist
python3 scripts/package_sealed.py v0.1.0-fleet.1 dist --neoc /path/to/neoc
```

The sealed build uses the published Linux neoc v0.4.0-alpha.2 CLI. Install the archive from GitHub on a scratch NeoCloud node before registering it in the shared catalog.

[Requirements](requirements/index.md) · [Approved OS 27 design and verification](requirements/designs/approved.md) · [GitHub releases](https://github.com/flying-dice/neocloud-keychain/releases)
