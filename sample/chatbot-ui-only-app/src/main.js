   // src/main.js
   import { createApp } from 'vue';
   import App from './App.vue';
   import { createVuetify } from 'vuetify';
   import * as components from 'vuetify/components';
   import * as directives from 'vuetify/directives';

   // Import Vuetify styles first
   import 'vuetify/styles';
   // Import MDI icons
   import '@mdi/font/css/materialdesignicons.css';

   const vuetify = createVuetify({
     components,
     directives,
     defaults: {
       VBtn: {
         variant: 'text',
       },
     },
     icons: {
       defaultSet: 'mdi',
     },
     theme: {
       defaultTheme: 'light'
     }
   });

   const app = createApp(App);
   app.use(vuetify);
   app.mount('#app');

