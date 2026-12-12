<script>
  import { middle } from './truncate.js';
  import { accountList, app, chooseLibrary, items, setLibraryOpen } from './keychain.svelte.js';

  let ready = $derived(app.status === 'ready' && !!app.items);
</script>

<aside id="library-pane" class="ui-workspace-primary ui-workspace-pane" aria-labelledby="library-title" data-testid="library-pane">
  <header class="ui-title-bar">
    <button id="library-back" class="ui-toolbar-icon ui-toolbar-icon--glass ui-workspace-primary-back ui-workspace-compact-toggle"
      type="button" aria-label={'Back to ' + (app.library || 'All Items')} data-testid="library-back" onclick={() => setLibraryOpen(false)}>
      <ui-image-view image="chevron.backward" point-size="17" symbol-weight="semibold" aria-hidden="true"></ui-image-view>
    </button>
  </header>
  <header class="ui-title-bar">
    <h2 id="library-title" class="ui-title-bar-title" tabindex="-1">Keychain</h2>
  </header>
  <nav class="ui-workspace-scroll ui-sidebar-content" aria-label="Library">
    <ul class="ui-list ui-list--spaced all-items">
      <li>
        <button class="ui-list-row ui-list-row--sidebar" type="button" aria-current={!app.compact && !app.library}
          data-testid="library-all-items" onclick={() => chooseLibrary('')}>
          <span class="ui-list-media"><ui-image-view image="key.fill" point-size="23" tint-color="currentColor" aria-hidden="true"></ui-image-view></span>
          <span class="ui-list-title">All Items</span>
          {#if ready}<span class="ui-list-secondary" data-testid="count-all">{items().length}</span>{/if}
          <ui-image-view class="ui-list-chevron ui-workspace-compact-accessory" image="chevron.forward" point-size="13"
            symbol-weight="semibold" tint-color="currentColor" aria-hidden="true"></ui-image-view>
        </button>
      </li>
    </ul>
    {#if ready && accountList().length}
      <section class="ui-section accounts" aria-labelledby="accounts-title">
        <h3 id="accounts-title" class="ui-section-header">Accounts</h3>
        <ul class="ui-list ui-list--spaced" data-testid="accounts">
          {#each accountList() as account (account.name)}
            <li>
              <button class="ui-list-row ui-list-row--sidebar" type="button" aria-current={!app.compact && app.library === account.name}
                aria-label={account.name + ', ' + account.count + (account.count === 1 ? ' item' : ' items')}
                data-testid={'account-' + account.name} onclick={() => chooseLibrary(account.name)}>
                <span class="ui-list-media"><ui-image-view image="person.crop.circle" point-size="17" tint-color="currentColor" aria-hidden="true"></ui-image-view></span>
                <span class="ui-list-title" use:middle={account.name}></span>
                <span class="ui-list-secondary">{account.count}</span>
                <ui-image-view class="ui-list-chevron ui-workspace-compact-accessory" image="chevron.forward" point-size="13"
                  symbol-weight="semibold" tint-color="currentColor" aria-hidden="true"></ui-image-view>
              </button>
            </li>
          {/each}
        </ul>
      </section>
    {/if}
  </nav>
</aside>
