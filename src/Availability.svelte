<script>
  import { app, check } from './keychain.svelte.js';
</script>

<!-- The availability check (story 014): checking, unavailable with the host's reason, or a failed check with Retry. -->
<div class="ui-inspector-header ui-inspector-header--stacked" data-testid="availability">
  <ui-icon-tile image="key.fill" point-size="24"></ui-icon-tile>
  <div data-testid="availability-status" role="status" aria-live="polite" aria-atomic="true">
    {#if app.status === 'checking'}
      <h2 class="ui-inspector-header-title" data-testid="availability-opening">
        Checking Keychain…
        <ui-activity-indicator-view indicator-style="medium" aria-hidden="true"></ui-activity-indicator-view>
      </h2>
    {:else if app.status === 'unavailable'}
      <div id="availability-unavailable" tabindex="-1" data-testid="availability-unavailable">
        <h2 class="ui-inspector-header-title">Keychain unavailable</h2>
        <p class="ui-section-footer" data-testid="availability-reason">{app.reason}</p>
      </div>
    {:else if app.status === 'failed'}
      <div data-testid="availability-error">
        <h2 class="ui-inspector-header-title">Couldn’t check Keychain</h2>
        <p class="ui-section-footer">Check your connection to this node and try again.</p>
      </div>
    {/if}
  </div>
  {#if app.retryShown}
    <button id="availability-retry" class="ui-toolbar-back" type="button"
      aria-disabled={app.checking ? 'true' : undefined} data-testid="availability-retry" onclick={() => check()}>Retry</button>
  {/if}
</div>
