<script>
  import { UIButton } from '../node_modules/uikit-lit/dist/components/atoms/button.js';
  import Availability from './Availability.svelte';
  import { app, can, choose, libraryTitle, load, noResults, openSheet, search, setLibraryOpen, summary, visible } from './keychain.svelte.js';
  import { key } from './item.js';
  import { middle } from './truncate.js';

  let ready = $derived(app.status === 'ready');
  let rows = $derived(visible());
</script>

<section id="items-pane" class="ui-workspace-list ui-workspace-list--plain ui-workspace-pane" aria-labelledby="items-title"
  data-testid="items-pane" inert={app.libraryOpen}>
  <header class="ui-title-bar">
    <button id="library-open" class="ui-toolbar-icon ui-toolbar-icon--glass ui-workspace-toggle" type="button" aria-label="Open Library"
      aria-controls="library-pane" aria-expanded={app.libraryOpen} data-testid="library-open" onclick={() => setLibraryOpen(true)}>
      <ui-image-view image="sidebar.leading" point-size="19" aria-hidden="true"></ui-image-view>
    </button>
    {#if ready && can('add')}
      <div class="ui-title-bar-actions">
        <button id="add-item" class="ui-toolbar-icon ui-toolbar-icon--glass" type="button" aria-label="Add Item" data-testid="add-item"
          onclick={openSheet}>
          <ui-image-view image="plus" point-size="19" aria-hidden="true"></ui-image-view>
        </button>
      </div>
    {/if}
  </header>
  <header class="ui-title-bar items-title-bar">
    <h1 id="items-title" class="ui-title-bar-title" tabindex="-1">{ready ? libraryTitle() : 'All Items'}</h1>
  </header>
  {#if ready && app.items}
    {#if app.items.length}
      <div class="ui-list-header">
        <p class="ui-list-header-summary" data-testid="count">{summary()}</p>
        <ui-search-text-field appearance="grouped" placeholder="Search items" accessibility-label="Search items"
          clear-button-mode="whileEditing" maxlength="200" text={app.query} data-testid="search"
          oneditingChanged={event => search(event.detail.text)}></ui-search-text-field>
      </div>
    {/if}
    <div class="ui-workspace-scroll ui-list-stack">
      {#if app.banner}
        <p class="ui-section-footer ui-section-footer--error" role="alert" data-testid="banner">
          {app.banner}
          <button class="ui-toolbar-back" type="button" data-testid="list-retry" onclick={() => load()}>Retry</button>
        </p>
      {/if}
      {#if !app.items.length}
        <ui-content-unavailable-view layout="compact" heading-level="2" image="key" text="No Items" data-testid="empty"
          secondary-text="Items you add appear here: a password to keep, or one this machine has already.">
          {#if can('add')}
            <ui-button configuration={UIButton.Configuration.filled()} title="Add Item…" data-testid="empty-add" onprimaryActionTriggered={openSheet}></ui-button>
          {/if}
        </ui-content-unavailable-view>
      {:else if !rows.length}
        <ui-content-unavailable-view layout="compact" heading-level="2" image="magnifyingglass" text="No Results"
          secondary-text={noResults()} data-testid="no-results"></ui-content-unavailable-view>
      {:else}
        <ul class="ui-list ui-list--plain ui-list--grouped-media" aria-label={libraryTitle()} data-testid="list">
          {#each rows as item (key(item))}
            {@const id = key(item)}
            <li>
              <button id={'item-' + id} class="ui-list-row ui-list-row--media" type="button" aria-current={!app.compact && id === app.selection}
                aria-label={item.service + ', account ' + item.account} data-testid={'item-' + item.service + '/' + item.account}
                onclick={() => choose(item)}>
                <ui-icon-tile image="key" point-size="22"></ui-icon-tile>
                <span class="ui-list-content">
                  <span class="ui-list-title" use:middle={item.service}></span>
                  <span class="ui-list-footnote ui-list-secondary"><span use:middle={item.account}></span></span>
                </span>
                <ui-image-view class="ui-list-accessory ui-list-chevron ui-workspace-compact-accessory" image="chevron.forward"
                  point-size="13" symbol-weight="semibold" tint-color="currentColor" aria-hidden="true"></ui-image-view>
              </button>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
  {:else if ready}
    <div class="ui-workspace-scroll">
      {#if app.banner}
        <ui-content-unavailable-view layout="compact" heading-level="2" image="exclamationmark.triangle" text="Keychain Didn’t Open"
          secondary-text={app.banner} role="alert" data-testid="load-failed">
          <ui-button configuration={UIButton.Configuration.filled()} title="Retry" data-testid="list-retry" onprimaryActionTriggered={() => load()}></ui-button>
        </ui-content-unavailable-view>
      {:else}
        <ui-content-unavailable-view layout="compact" heading-level="2" configuration="loading" text="Opening the keychain"
          role="status" data-testid="loading"></ui-content-unavailable-view>
      {/if}
    </div>
  {:else if app.compact}
    <!-- Below 700 the availability status continues this pane under its heading (approved Fleet port, story 014). -->
    <div class="ui-workspace-scroll ui-detail-stack">
      <Availability />
    </div>
  {/if}
</section>
