import { mount } from 'svelte';
import './uikit.js';
import './style.css';
import App from './App.svelte';

// The opening sentence in index.html is for a browser that has not run the window yet.
document.getElementById('opening')?.remove();
mount(App, { target: document.body });
