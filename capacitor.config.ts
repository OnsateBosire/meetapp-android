import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.margrens.meetapp',
  appName: 'MeetApp',
  webDir: 'www',

  server: {
    url: 'https://meetapp.pythonanywhere.com',
    cleartext: false,
    allowNavigation: [
      'meetapp.pythonanywhere.com'
    ]
  },

  android: {
    allowMixedContent: false
  }
};

export default config;
