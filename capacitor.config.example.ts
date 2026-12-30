import type { CapacitorConfig } from '@capacitor/cli';
const config: CapacitorConfig = {
  appId: 'com.example.videotomp3',
  appName: 'Video to MP3',
  webDir: 'dist',
  server: { url: 'https://your-published-web-app.example.com', cleartext: false }
};
export default config;
