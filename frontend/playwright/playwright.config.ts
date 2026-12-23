import { defineConfig } from '@playwright/test';

// Run from frontend/:  npm run test:e2e   (add --headed to watch the browser)
// Needs the backend (port 8000) and the frontend dev server (port 5173) running.
export default defineConfig({
    testDir: '.',
    use: {
        baseURL: process.env.BASE_URL ?? 'http://localhost:5173',
        // Set SLOWMO=1000 to slow every action down for demos or debugging.
        launchOptions: {
            slowMo: Number(process.env.SLOWMO ?? 0),
        },
    },
});
