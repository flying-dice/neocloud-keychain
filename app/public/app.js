import { observeWorkspaceBreakpointFocus } from './uikit.js';

const workspace = document.querySelector('[data-testid="workspace"]');
const library = document.querySelector('#library-pane');
const items = document.querySelector('[data-testid="items-pane"]');
const detail = document.querySelector('[data-testid="detail-pane"]');
const openLibrary = document.querySelector('#library-open');
const back = document.querySelector('#library-back');
const wide = matchMedia('(min-width: 900px)');

function showLibrary(open, moveFocus = true) {
  workspace.classList.toggle('show-primary', open);
  openLibrary.setAttribute('aria-expanded', String(open));
  items.inert = open;
  detail.inert = open;
  if (moveFocus) (open ? back : openLibrary).focus();
}

openLibrary.hidden = back.hidden = false;
openLibrary.addEventListener('click', () => showLibrary(true));
back.addEventListener('click', () => showLibrary(false));
workspace.querySelector('.ui-workspace-scrim').addEventListener('click', () => showLibrary(false));
workspace.addEventListener('keydown', event => {
  if (event.key === 'Escape' && workspace.classList.contains('show-primary')) {
    showLibrary(false);
  }
});
observeWorkspaceBreakpointFocus(workspace, {
  breakpoints: [wide],
  onChange({ matches }) {
    if (matches && workspace.classList.contains('show-primary')) showLibrary(false, false);
  },
  fallback: () => wide.matches ? library.querySelector('h2') : openLibrary,
});

const checking = document.querySelector('#checking');
const unavailable = document.querySelector('#unavailable');
const failed = document.querySelector('#failed');
const reason = document.querySelector('#reason');
const retry = document.querySelector('#retry');

async function checkAvailability() {
  if (retry.getAttribute('aria-disabled') === 'true') return;
  const wasRetry = !retry.hidden;
  retry.setAttribute('aria-disabled', 'true');
  checking.hidden = false;
  unavailable.hidden = failed.hidden = true;
  try {
    const response = await fetch(new URL('./api/health', import.meta.url), {
      cache: 'no-store',
      signal: AbortSignal.timeout(8000),
    });
    if (!response.ok) throw new Error('Health request failed');
    const health = await response.json();
    if (health?.status !== 'ok' || health.readiness !== 'partial' ||
        health.credential_access !== false || typeof health.reason !== 'string' || !health.reason.trim()) {
      throw new Error('Unsupported health response');
    }
    reason.textContent = health.reason;
    unavailable.hidden = false;
    if (wasRetry && document.activeElement === retry) unavailable.focus();
    retry.hidden = true;
  } catch {
    failed.hidden = retry.hidden = false;
  } finally {
    checking.hidden = true;
    retry.removeAttribute('aria-disabled');
  }
}

retry.addEventListener('click', checkAvailability);
void checkAvailability();
