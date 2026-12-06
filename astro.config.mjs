import { defineConfig } from "astro/config";

// Served from GitHub Pages at https://levimelo.github.io/pegasus-encyclopedia/
export default defineConfig({
  site: "https://levimelo.github.io",
  base: "/pegasus-encyclopedia",
  trailingSlash: "always",
  build: { format: "directory" },
  vite: { build: { chunkSizeWarningLimit: 2000 } },
});
