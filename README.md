# Keychain for NeoCloud

An early Framework7 port of the Keychain window. It shows whether this NeoCloud node can reach a host credential service. The current deployment has no host credential adapter with owner authorization. The window shows the unavailable state.

This prerelease has no endpoint for listing, adding, revealing, copying or deleting credentials. It does not read the host keyring or substitute a database, app config or browser storage for the host credential store. A narrowly scoped operator-installed adapter needs to authenticate the owner, keep secrets in the operating system credential store, and authorize each reveal or destructive operation. The browser will also need an isolated trusted origin and no-store responses before that capability can be available.

## Verification and releases

```sh
python3 -I scripts/check_links.py requirements
python3 -m unittest discover -s tests
node --input-type=module --check < app/public/app.js
python3 scripts/package_release.py v0.1.0-preview.1 dist
```

[Requirements](requirements/index.md) · [Approved OS 27 design and verification](requirements/designs/approved.md) · [GitHub releases](https://github.com/flying-dice/neocloud-keychain/releases)

Install the archive from GitHub through the NeoCloud catalog to a scratch node first. `GET /apps/keychain/api/health` reports whether the preview is loaded and labels readiness as partial.
