import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
    plugins: [
        tailwindcss(),
    ],
    build: {
        outDir: 'app/static/dist',
        rollupOptions: {
            input: {
                app: "app/static/js/app.js",
            },
            output: {
                entryFileNames: "app.js",
                assetFileNames: (assetInfo) => {
                    if (assetInfo.names?.[0]?.endsWith(".css")) {
                        return 'app.css';
                    }
                    return "assets/[name][extname]";
                }
            }
        },
    }
})