import { app, api, barButton, drawDrawer, escape, icon, paneBar } from './common.js';

const workspace = document.querySelector('#workspace');
let capability;
let statusError = '';
const library = `<div class="side-inner"><h1 class="draw-title">Keychain</h1>
  <div class="list admin-list"><ul><li><div class="item-content nav-choice" aria-current="page">
  <div class="item-media">${icon('key')}</div><div class="item-inner"><span class="item-title">All Items</span></div>
  </div></li></ul></div>
</div>`;

function render() {
  document.querySelector('#sidebar').innerHTML = library;
  drawDrawer(library);
  const back = barButton('Library', 'sidebar', 'data-action="library"');
  const add = barButton('Add Item unavailable', 'add', 'disabled');
  const explanation = statusError || capability?.reason || 'Checking the credential service.';
  document.querySelector('#primary').innerHTML = paneBar('', '<span class="drawer-trigger">' + back + '</span>', add)
    + `<div class="admin-content"><div class="workspace-inner">
      <h1 class="view-title">All Items</h1>
      <section class="notice-state" aria-label="Credential access">
        <span class="admin-icon hero-icon">${icon('lock')}</span>
        <h2>Credential access unavailable</h2>
        <p>${escape(explanation)}</p>
        <button type="button" class="button button-tinted" data-action="retry">Check again</button>
      </section>
    </div></div>`;
  document.querySelector('#detail').innerHTML = paneBar('')
    + `<div class="admin-content"><div class="detail-inner">
      <div class="admin-icon hero-icon">${icon('key')}</div>
      <h2 class="detail-title">Keychain</h2>
      <p class="subtext">Credential details are available after the host service authorizes access.</p>
    </div></div>`;
  workspace.querySelector('[data-action=library]')?.addEventListener('click', () => {
    app.panel.open('left');
  });
  workspace.querySelector('[data-action=retry]')?.addEventListener('click', refresh);
}

async function refresh() {
  try {
    capability = await api('capabilities');
    statusError = '';
  } catch {
    statusError = 'The app could not check the credential service.';
  }
  render();
}

render();
refresh();
