// Bundles the card into one ES module and copies it into the integration,
// which serves it automatically (no manual Lovelace resource needed).
import { build, context } from "esbuild";
import { copyFileSync, mkdirSync } from "node:fs";

const outfile = "dist/pdc-darts-card.js";
const bundled = "../custom_components/pdc_darts/frontend/pdc-darts-card.js";
const options = {
  entryPoints: ["src/pdc-darts-card.ts"],
  bundle: true,
  format: "esm",
  target: "es2022",
  minify: true,
  sourcemap: false,
  legalComments: "inline",
  outfile,
  plugins: [
    {
      name: "copy-to-integration",
      setup(b) {
        b.onEnd((result) => {
          if (result.errors.length) return;
          mkdirSync("../custom_components/pdc_darts/frontend", { recursive: true });
          copyFileSync(outfile, bundled);
          console.log(`built ${outfile} -> ${bundled}`);
        });
      },
    },
  ],
};

if (process.argv.includes("--watch")) {
  const ctx = await context(options);
  await ctx.watch();
} else {
  await build(options);
}
