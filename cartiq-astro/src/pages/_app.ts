import type { App } from 'vue';
import { createPinia } from 'pinia';

export const pinia = createPinia();

export default (app: App) => {
  app.use(pinia);
};
