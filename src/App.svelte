<script>
  import { onMount } from 'svelte';
  import { app, setLibraryOpen, start } from './keychain.svelte.js';
  import Library from './Library.svelte';
  import ItemList from './ItemList.svelte';
  import DetailPane from './DetailPane.svelte';
  import Dialogs from './Dialogs.svelte';

  onMount(start);
</script>

<ui-window draws-system-chrome="false" tint-color="light-dark(#5e53f5, #b8aefc)">
  <main id="workspace" class="ui-workspace" class:keychain-status={app.status !== 'ready'} class:show-primary={app.libraryOpen}
    class:show-detail={app.showDetail} data-testid="workspace">
    <Library />
    <ItemList />
    <DetailPane />
    <div class="ui-workspace-scrim" aria-hidden="true" data-testid="library-scrim" onclick={() => setLibraryOpen(false)}></div>
  </main>
  <Dialogs />
</ui-window>
