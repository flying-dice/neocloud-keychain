<script>
  import { UIButton } from '../node_modules/uikit-lit/dist/components/atoms/button.js';
  import { UIMenu, UIMenuAction } from '../node_modules/uikit-lit/dist/foundation/menu.js';
  import Availability from './Availability.svelte';
  import { app, can, copyAccount, hidePassword, libraryTitle, selected, showList, showPassword } from './keychain.svelte.js';

  let ready = $derived(app.status === 'ready');
  let item = $derived(ready ? selected() : undefined);
  let reveal = $derived(app.reveal);

  // Kit configurations are objects: Svelte sets a defined element's property rather than its attribute.
  const tinted = UIButton.Configuration.tinted;
  const plain = UIButton.Configuration.plain;

  const moreMenu = () => new UIMenu({
    children: [
      new UIMenuAction({ title: 'Copy Account', image: 'doc.on.doc', handler: () => copyAccount() }),
      ...(can('delete') ? [new UIMenuAction({ title: 'Delete Item', image: 'trash', attributes: ['destructive'],
        handler: () => { app.confirmDelete = true; } })] : []),
    ],
  });
</script>

<section id="detail-pane" class="ui-workspace-detail ui-workspace-pane" aria-label={ready ? 'Item' : 'Keychain availability'}
  data-testid="detail-pane" inert={app.libraryOpen}>
  {#if !ready}
    <header class="ui-title-bar"></header>
    <!-- Below 700 the status continues the All Items pane instead (ItemList). -->
    <div class="ui-workspace-scroll ui-detail-stack">
      {#if !app.compact}<Availability />{/if}
    </div>
  {:else}
    <header class="ui-title-bar">
      <button id="detail-back" class="ui-toolbar-back ui-workspace-detail-back" type="button" aria-label={'Back to ' + libraryTitle()}
        data-testid="detail-back" onclick={() => showList()}>
        <ui-image-view image="chevron.backward" point-size="17" symbol-weight="semibold" aria-hidden="true"></ui-image-view>
        <span>{libraryTitle()}</span>
      </button>
      {#if item}
        <div class="ui-title-bar-actions">
          <ui-button class="ui-toolbar-icon ui-toolbar-icon--glass" configuration={plain()} image="ellipsis" aria-label="More for item"
            shows-menu-as-primary-action menu={moreMenu()} data-testid="detail-more"></ui-button>
        </div>
      {/if}
    </header>
    <div class="ui-workspace-scroll ui-detail-stack" data-testid="detail">
      {#if !item}
        {#if app.items?.length}
          <ui-content-unavailable-view layout="compact" heading-level="2" image="key" text="No Item Selected"
            secondary-text="Choose an item to see its details." data-testid="detail-empty"></ui-content-unavailable-view>
        {/if}
      {:else}
        <header class="ui-inspector-header ui-inspector-header--stacked">
          <ui-icon-tile image="key.fill" point-size="32"></ui-icon-tile>
          <h2 id="detail-title" class="ui-inspector-header-title" tabindex="-1" data-testid="detail-title">{item.service}</h2>
          <p class="ui-list-subtitle ui-list-secondary">Saved credential</p>
        </header>
        <section class="ui-section" aria-label="Credential">
          <ul class="ui-list ui-list--inset-grouped">
            <li class="ui-list-row">
              <span class="ui-list-content">Account</span>
              <span class="ui-list-secondary account" data-testid="detail-account">{item.account}</span>
            </li>
            <li class="ui-list-row" data-testid="password-row">
              <span class="ui-list-content">Password</span>
              {#if reveal.state === 'shown'}
                <span class="ui-list-value ui-list-value--mono" data-testid="password">{reveal.password}</span>
              {:else if reveal.state === 'asking'}
                <span class="ui-list-footnote ui-list-secondary" role="status" data-testid="password-asking">
                  <ui-activity-indicator-view indicator-style="medium"></ui-activity-indicator-view><span>Asking the keychain…</span>
                </span>
              {:else}
                <span class="ui-masked-value" role="img" aria-label="Password hidden" data-testid="password-hidden">●●●●●●●●</span>
              {/if}
              {#if can('reveal') && reveal.state !== 'asking'}
                <ui-button id="password-toggle" configuration={tinted()} button-size="medium" corner-style="capsule"
                  title={reveal.state === 'shown' ? 'Hide' : 'Show'} aria-label={reveal.state === 'shown' ? 'Hide password' : 'Show password'}
                  data-testid="password-toggle"
                  onprimaryActionTriggered={() => reveal.state === 'shown' ? hidePassword() : showPassword()}></ui-button>
              {/if}
            </li>
          </ul>
          {#if reveal.state === 'failed'}
            <p class="ui-section-footer ui-section-footer--error" role="alert" data-testid="password-error">{reveal.error}</p>
          {:else if reveal.state === 'asking'}
            <p class="ui-section-footer">The keychain may ask you to allow this. Answer it to continue.</p>
          {:else if reveal.state === 'shown'}
            <p class="ui-section-footer">It is hidden again when you leave this item or close the window.</p>
          {/if}
          {#if app.copied}<p class="ui-section-footer" role="status" data-testid="copied">Copied</p>{/if}
        </section>
        {#if can('delete')}
          <section class="ui-section" aria-label="Delete">
            {#if app.removing}
              <p class="ui-list-footnote ui-list-secondary" role="status" data-testid="deleting">
                <ui-activity-indicator-view indicator-style="medium"></ui-activity-indicator-view><span>Deleting…</span>
              </p>
            {:else}
              <div>
                <button class="ui-action-button ui-action-button--large ui-action-button--danger" type="button" data-testid="delete-item"
                  onclick={() => { app.confirmDelete = true; }}>
                  <ui-image-view image="trash" point-size="17" tint-color="currentColor" aria-hidden="true"></ui-image-view>Delete Item
                </button>
              </div>
            {/if}
            {#if app.removeError}
              <p class="ui-section-footer ui-section-footer--error" role="alert" data-testid="delete-error">{app.removeError}</p>
            {/if}
          </section>
        {/if}
      {/if}
    </div>
  {/if}
</section>
