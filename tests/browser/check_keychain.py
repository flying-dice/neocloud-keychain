"""Exercise the Keychain health states and navigation against extracted sealed bytes."""

import argparse
from itertools import product
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from playwright.sync_api import expect, sync_playwright

from fixture import HEALTH, MOUNT, UNAVAILABLE, serve

DEVICES = {
    "Minimum phone": (360, 420, 1),
    "iPhone": (402, 874, 3),
    "iPad mini": (744, 1133, 2),
    "iPad": (1032, 1376, 2),
}
TOOLKIT = {"app.css", "app.js", "uikit.css", "uikit.js"}


def unavailable(page):
    notice = page.get_by_test_id("availability-unavailable")
    expect(notice).to_be_visible()
    expect(notice).to_contain_text("Keychain unavailable")
    expect(page.get_by_test_id("availability-reason")).to_have_text(UNAVAILABLE["reason"])
    expect(page.get_by_test_id("availability-error")).to_be_hidden()
    expect(page.get_by_test_id("availability-opening")).to_be_hidden()


def target_size(control):
    bounds = control.bounding_box()
    assert bounds and bounds["width"] >= 44 and bounds["height"] >= 44, bounds


def focus_ring(control):
    expect(control).to_be_focused()
    assert control.evaluate("""element => {
        const style = getComputedStyle(element);
        return element.matches(':focus-visible') &&
            (style.outlineStyle !== 'none' || style.boxShadow !== 'none');
    }""")


def no_credential_controls(page):
    assert page.locator("input, textarea, select, form, [contenteditable=true]").count() == 0
    for control in page.get_by_role("button").all():
        assert control.get_attribute("data-testid") in {
            "library-open", "library-back", "availability-retry", "library-all-items",
        }, control.get_attribute("aria-label") or control.inner_text()


def layout(page, width):
    library = page.get_by_test_id("library-pane")
    items = page.get_by_test_id("items-pane")
    detail = page.get_by_test_id("detail-pane")
    expect(items).to_be_visible()
    if width >= 900:
        expect(library).to_be_visible()
        expect(detail).to_be_visible()
        expect(page.get_by_test_id("library-open")).to_be_hidden()
        assert library.bounding_box()["x"] < items.bounding_box()["x"] < detail.bounding_box()["x"]
        expect(detail.get_by_test_id("availability-unavailable")).to_be_visible()
        return

    expect(library).to_be_hidden()
    if width >= 700:
        expect(detail).to_be_visible()
        assert items.bounding_box()["x"] < detail.bounding_box()["x"]
    else:
        expect(detail).to_be_visible()
        assert items.bounding_box()["y"] < detail.bounding_box()["y"]
    expect(detail.get_by_test_id("availability-unavailable")).to_be_visible()
    open_library = page.get_by_test_id("library-open")
    target_size(open_library)
    open_library.tap()
    expect(library).to_be_visible()
    if width < 700:
        expect(items).to_be_hidden()
        expect(detail).to_be_hidden()
    no_credential_controls(page)
    back = page.get_by_test_id("library-back")
    target_size(back)
    back.tap()
    expect(library).to_be_hidden()
    expect(open_library).to_be_focused()
    open_library.press("Enter")
    expect(library).to_be_visible()
    page.keyboard.press("Escape")
    expect(library).to_be_hidden()
    expect(open_library).to_be_focused()
    focus_ring(open_library)


def responsive_focus(page, width, height):
    opener = page.get_by_test_id("library-open")
    back = page.get_by_test_id("library-back")
    title = page.get_by_test_id("library-pane").get_by_role("heading", name="Keychain")
    tablet = {"width": width, "height": height}
    wide = {"width": 1032, "height": height}

    expect(opener).to_be_focused()
    page.set_viewport_size(wide)
    expect(title).to_be_focused()
    page.set_viewport_size(tablet)
    expect(opener).to_be_focused()

    page.keyboard.press("Enter")
    expect(back).to_be_focused()
    page.set_viewport_size(wide)
    expect(title).to_be_focused()


def recovery(page, finish, replies, first_reply, activate):
    opening = page.get_by_test_id("availability-opening")
    expect(opening).to_be_visible()
    expect(page.get_by_test_id("availability-retry")).to_be_hidden()
    no_credential_controls(page)
    if first_reply is None:
        expect(page.get_by_test_id("availability-error")).to_be_visible(timeout=12000)
        assert len(replies) == 1, replies
        replies.pop().abort()
    else:
        finish(*first_reply)

    error = page.get_by_test_id("availability-error")
    retry = page.get_by_test_id("availability-retry")
    expect(error).to_be_visible()
    expect(page.get_by_test_id("availability-unavailable")).to_be_hidden()
    expect(error).to_contain_text("Couldn’t check Keychain")
    expect(page.get_by_test_id("availability-status")).to_have_attribute("aria-live", "polite")
    target_size(retry)
    no_credential_controls(page)
    if activate == "keyboard":
        for _ in range(6):
            if retry.evaluate("el => document.activeElement === el"):
                break
            page.keyboard.press("Tab")
        focus_ring(retry)
    with page.expect_request(lambda request: urlsplit(request.url).path == HEALTH):
        if activate == "keyboard":
            page.keyboard.press("Enter")
        else:
            retry.tap()
    expect(opening).to_be_visible()
    expect(retry).to_have_attribute("aria-disabled", "true")
    if activate == "keyboard":
        focus_ring(retry)
        page.keyboard.press("Enter")
    assert len(replies) == 1, replies
    finish(200, UNAVAILABLE)
    unavailable(page)
    if activate == "keyboard":
        focus_ring(page.get_by_test_id("availability-unavailable"))


def assert_storage_empty(page, context):
    assert context.cookies() == []
    assert page.evaluate("""async () => localStorage.length === 0 &&
        sessionStorage.length === 0 &&
        (!self.indexedDB?.databases || (await indexedDB.databases()).length === 0) &&
        (!self.caches || (await caches.keys()).length === 0) &&
        (!navigator.serviceWorker || (await navigator.serviceWorker.getRegistrations()).length === 0)""")


def run(browser, mount, public_dir, device, scheme, first_reply=None, activate=None, *, state=""):
    width, height, scale = DEVICES[device]
    context = browser.new_context(
        viewport={"width": width, "height": height}, device_scale_factor=scale,
        has_touch=True, color_scheme=scheme,
    )
    try:
        page = context.new_page()
        page.set_default_timeout(4500)
        expect.set_options(timeout=4500)
        errors = []
        assets = {}
        health_requests = []
        pending = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        mount_path = urlsplit(mount).path
        health_path = f"{mount_path}/api/health"

        def handle(route):
            request = route.request
            path = urlsplit(request.url).path
            requested = request.url.split("?", 1)[0]
            if requested == f"{mount}/api/health" and request.method == "GET":
                health_requests.append((request.method, path))
                if request.post_data or "authorization" in request.headers:
                    errors.append("Availability GET included a body or authorization")
                if activate is None:
                    route.fulfill(status=200, json=UNAVAILABLE)
                else:
                    pending.append(route)
            elif request.method == "GET" and (
                requested == mount or requested.startswith(f"{mount}/")
                and not path.startswith(f"{mount_path}/api/")
            ):
                route.continue_()
            else:
                errors.append(f"Unexpected request {request.method} {request.url}")
                route.abort()

        def record_asset(response):
            path = urlsplit(response.url).path
            if path != health_path:
                assert path not in assets or assets[path].status == response.status
                assets[path] = response

        def finish(status, body):
            assert len(pending) == 1, health_requests
            request_route = pending.pop()
            if status == 0:
                request_route.abort("internetdisconnected")
            elif isinstance(body, str):
                request_route.fulfill(status=status, body=body, content_type="application/json")
            else:
                request_route.fulfill(status=status, json=body)

        context.route("**/*", handle)
        page.on("response", record_asset)
        target = (f"{mount}/" if device == "iPad mini" else mount) + state
        with page.expect_request(lambda request: urlsplit(request.url).path == health_path):
            page.goto(target, wait_until="domcontentloaded")
        assert page.url == target
        workspace = page.get_by_test_id("workspace")
        expect(workspace).to_be_visible()
        if activate is None:
            unavailable(page)
            layout(page, width)
            if device == "iPad mini" and scheme == "light" and not state:
                responsive_focus(page, width, height)
            assert len(health_requests) == 1, health_requests
        else:
            recovery(page, finish, pending, first_reply, activate)
            assert len(health_requests) == 2, health_requests
        no_credential_controls(page)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.evaluate(f"matchMedia('(prefers-color-scheme: {scheme})').matches")
        background = page.get_by_test_id("detail-pane").evaluate("el => getComputedStyle(el).backgroundColor")
        red, green, blue = map(int, re.findall(r"\d+", background)[:3])
        assert (max(red, green, blue) < 128) == (scheme == "dark"), background
        assert_storage_empty(page, context)
        page.wait_for_load_state("load")
        assert not errors, errors
        checked = set()
        for path, response in assets.items():
            relative = "index.html" if path in (mount_path, f"{mount_path}/") else unquote(path.removeprefix(f"{mount_path}/"))
            assert response.ok, (path, response.status)
            assert response.body() == (public_dir / relative).read_bytes(), path
            checked.add(Path(relative).name)
        assert TOOLKIT <= checked, checked
    finally:
        context.close()


def before_javascript(browser, mount):
    context = browser.new_context(java_script_enabled=False)
    try:
        page = context.new_page()
        requests = []
        page.on("request", lambda request: requests.append(urlsplit(request.url).path))
        page.goto(mount)
        opening = page.get_by_test_id("availability-opening")
        expect(opening).to_be_visible()
        expect(opening).to_contain_text(re.compile(r"checking|opening", re.IGNORECASE))
        assert HEALTH not in requests, requests
        no_credential_controls(page)
    finally:
        context.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=("chromium", "webkit"), required=True)
    parser.add_argument("--public-dir", type=Path, required=True)
    parser.add_argument("--browser-executable", type=Path)
    args = parser.parse_args()
    cases = [
        ("unavailable", device, scheme, None, None)
        for device, scheme in product(DEVICES, ("light", "dark"))
    ]
    cases.extend([
        ("failed GET", "iPad", "light", (503, {"error": "Test transport failure"}), "keyboard"),
        ("unsupported adapter", "iPhone", "dark", (200, {**UNAVAILABLE, "credential_access": True}), "touch"),
        ("invalid JSON", "iPhone", "light", (200, "{invalid"), "touch"),
        ("empty explanation", "iPhone", "light", (200, {**UNAVAILABLE, "reason": ""}), "touch"),
        ("offline", "iPhone", "dark", (0, None), "touch"),
        ("timeout", "iPhone", "dark", None, "touch"),
    ])
    failures = []
    with sync_playwright() as playwright, serve(args.public_dir) as mount:
        browser = getattr(playwright, args.browser).launch(executable_path=args.browser_executable)
        try:
            before_javascript(browser, mount)
            print(f"{args.browser} opening before JavaScript passed", flush=True)
        except Exception as failure:
            failures.append(f"{args.browser} opening before JavaScript\n{failure}")
        for name, device, scheme, reply, activate in cases:
            label = f"{args.browser} {device} {scheme} {name}"
            try:
                run(browser, mount, args.public_dir, device, scheme, reply, activate)
                print(f"{label} passed", flush=True)
            except Exception as failure:
                failures.append(f"{label}\n{failure}")
        with serve(args.public_dir, MOUNT + "@preview") as preview:
            for device in ("iPhone", "iPad mini"):
                try:
                    run(browser, preview, args.public_dir, device, "light", state="?pane=all%20items#library")
                    print(f"{args.browser} {device} isolated revision mount passed", flush=True)
                except Exception as failure:
                    failures.append(f"{args.browser} {device} isolated revision mount\n{failure}")
        browser.close()
    if failures:
        raise AssertionError("\n\n".join(failures))


if __name__ == "__main__":
    main()
