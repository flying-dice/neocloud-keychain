# Keychain browser acceptance

The browser checks exercise [NeoCloud availability](../../requirements/stories/014-check-keychain-availability.md) using the public assets extracted from the release-format archive. The test server preserves the installed mount and serves the archive bytes directly. Playwright provides the read-only health responses and checks that assets and requests stay within the mount.

Use the published Linux NeoCloud CLI to seal the built assets, then extract and run the same suite as CI:

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm run build
python3 scripts/package_sealed.py v0.0.0-ci /tmp/keychain-release --neoc /path/to/neoc
tar -xf /tmp/keychain-release/keychain-0.0.0-ci-linux_x64.app.ntar -C /tmp/keychain-release
python3 -m pip install -r tests/browser/requirements.txt
python3 -m playwright install chromium webkit
python3 -B tests/browser/check_keychain.py --browser chromium --public-dir /tmp/keychain-release/public
python3 -B tests/browser/check_keychain.py --browser webkit --public-dir /tmp/keychain-release/public
```
