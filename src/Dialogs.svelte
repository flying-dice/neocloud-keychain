<script>
  import { add, app, cancelSheet, closeSheet, edit, ready, remove, selected } from './keychain.svelte.js';

  let sheet = $state();
  let discard = $state();
  let alert = $state();
  let item = $derived(selected());

  // Native modal dialogs keep platform focus, Escape and modal accessibility (fleet-dialog).
  $effect(() => {
    if (app.sheet && !sheet.open) { sheet.showModal(); sheet.querySelector('input')?.focus(); }
    if (!app.sheet && sheet.open) sheet.close();
  });
  $effect(() => {
    const asking = !!app.sheet?.discarding;
    if (asking && !discard.open) discard.showModal();
    if (!asking && discard.open) discard.close();
  });
  $effect(() => {
    if (app.confirmDelete && item && !alert.open) alert.showModal();
    if ((!app.confirmDelete || !item) && alert.open) alert.close();
  });

  const fields = [['service', 'Service', 'text'], ['account', 'Account', 'text'], ['password', 'Password', 'password']];

  function keepEditing() {
    if (app.sheet) app.sheet.discarding = false;
  }
</script>

<dialog bind:this={sheet} class="ui-sheet ui-sheet--form" aria-labelledby="new-item-title" data-testid="add-sheet"
  oncancel={event => { event.preventDefault(); cancelSheet(); }}>
  {#if app.sheet}
    <form class="ui-sheet-form" novalidate onsubmit={event => { event.preventDefault(); void add(); }}>
      <h2 id="new-item-title">New Item</h2>
      <div class="ui-section">
        {#each fields as [name, label, type] (name)}
          <label class="ui-section">
            <span class="ui-section-header">{label}</span>
            <input {name} {type} disabled={app.sheet.busy} value={app.sheet[name]} autocomplete="off" autocapitalize="off" spellcheck="false"
              maxlength={name === 'password' ? 4100 : 300} aria-invalid={name === 'password' && !!app.sheet.error}
              aria-describedby="new-item-footer" data-testid={'add-' + name}
              oninput={event => edit(name, event.currentTarget.value)}>
          </label>
        {/each}
      </div>
      <p id="new-item-footer" class="ui-section-footer" class:ui-section-footer--error={!!app.sheet.error} role="status"
        data-testid="add-footer">
        {app.sheet.error || 'Leave the password empty for an item the keychain already has.'}
      </p>
      <div class="ui-sheet-actions">
        <button class="ui-action-button" type="button" disabled={app.sheet.busy} data-testid="add-cancel" onclick={cancelSheet}>Cancel</button>
        {#if app.sheet.busy}
          <ui-activity-indicator-view indicator-style="medium" role="status" aria-label="Adding" data-testid="adding"></ui-activity-indicator-view>
        {:else}
          <button class="ui-action-button ui-action-button--prominent" type="submit" disabled={!ready()} data-testid="add-confirm">Add</button>
        {/if}
      </div>
    </form>
  {/if}
</dialog>

<dialog bind:this={discard} class="ui-sheet" aria-labelledby="discard-title" data-testid="discard-sheet"
  oncancel={event => { event.preventDefault(); keepEditing(); }}>
  <h2 id="discard-title">Discard this item?</h2>
  <div class="ui-sheet-choices">
    <button class="ui-sheet-option danger" type="button" data-testid="discard-changes" onclick={closeSheet}>Discard Changes</button>
    <button class="ui-sheet-option" type="button" data-testid="keep-editing" onclick={keepEditing}>Keep Editing</button>
  </div>
</dialog>

<dialog bind:this={alert} class="ui-sheet" aria-labelledby="delete-title" aria-describedby="delete-message" data-testid="delete-alert"
  oncancel={event => { event.preventDefault(); app.confirmDelete = false; }}>
  {#if item}
    <h2 id="delete-title">Delete {item.service}?</h2>
    <p id="delete-message" class="ui-section-footer">
      The password of {item.account} is deleted from the keychain of this machine, for every program that uses it. This can’t be undone.
    </p>
    <div class="ui-sheet-actions">
      <button class="ui-action-button" type="button" data-testid="delete-cancel" onclick={() => { app.confirmDelete = false; }}>Cancel</button>
      <button class="ui-action-button ui-action-button--danger" type="button" data-testid="delete-confirm" onclick={() => remove()}>Delete</button>
    </div>
  {/if}
</dialog>
