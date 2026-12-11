import 'uikit-lit/styles/fleet-toolbar';
import 'uikit-lit/styles/fleet-workspace';
import 'uikit-lit/styles/fleet-list';
import '../node_modules/uikit-lit/dist/foundation/system-fonts.js';
import '../node_modules/uikit-lit/dist/components/templates/window.js';
import { UIImage } from '../node_modules/uikit-lit/dist/foundation/image.js';
export { observeWorkspaceBreakpointFocus } from 'uikit-lit/foundation';

const files = import.meta.glob('../node_modules/@phosphor-icons/core/assets/regular/{caret-left,key,sidebar-simple}.svg', {
  eager: true, query: '?raw', import: 'default',
});
UIImage.registerBundledSvgSymbols(files);
