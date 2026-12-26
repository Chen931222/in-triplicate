import adapter from '@aws-amplifygen3/adapter-sveltekit';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [sveltekit({ adapter: adapter() })],
  // Left alone, the adapter packs the CommonJS builds of these into ES modules, where require() and named exports are lost
  // and every API route fails once deployed. Vite packs their ES builds first instead.
  ssr: { noExternal: [/^@aws-amplifygen3\//, /^@aws-sdk\//, /^@smithy\//, /^@aws-crypto\//] },
  server: { port: 5210, strictPort: true },
  preview: { port: 5210, strictPort: true }
});
