import 'virtual:uno.css';
import './styles.css';
import App from './App.svelte';
import { hydrate, mount } from 'svelte';

const target = document.getElementById('app')!;
const app = target.hasAttribute('data-prerendered')
  ? hydrate(App, { target })
  : mount(App, { target });

export default app;

