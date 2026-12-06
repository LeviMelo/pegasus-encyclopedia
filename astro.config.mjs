import { defineConfig } from "astro/config";

// Served from GitHub Pages at https://levimelo.github.io/pegasus-encyclopedia/
export default defineConfig({
  site: "https://levimelo.github.io",
  base: "/pegasus-encyclopedia",
  trailingSlash: "always",
  build: { format: "directory" },
  // the names a reader may type for a section: each goes to the section
  redirects: Object.fromEntries(Object.entries({
    linkages: "links", linkage: "links", link: "links", vocabulary: "vocabularies", subject: "subjects",
    dataset: "datasets", system: "systems", columns: "variables", column: "variables", variable: "variables",
    route: "routes", code: "codes", lookup: "codes", guides: "guide", edition: "editions", cite: "about",
    crosswalk: "crosswalks", bridges: "crosswalks", geography: "context", "open-questions": "questions",
  }).map(([from, to]) => [`/${from}/`, `/pegasus-encyclopedia/${to}/`])),
  vite: { build: { chunkSizeWarningLimit: 2000 } },
});
