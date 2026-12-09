import { createRequire } from "node:module";
import { readFile } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { join } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
const proofs = join(root, "proofs");
const capturePackage = process.env.HOVR_CAPTURE_PACKAGE || join(root, "package.json");
const require = createRequire(capturePackage);
const puppeteer = require("puppeteer-core");
const chrome = process.env.HOVR_CHROME ||
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  args: ["--hide-scrollbars", "--disable-gpu", "--disable-crash-reporter"],
});

try {
  const page = await browser.newPage();
  const directions = ["togloom", "ayan", "khev", "comparison", "toos-cover", "toos-proof", "toos-symbols"];
  const vectorPages = [];

  for (const direction of directions) {
    const comparison = direction === "comparison";
    await page.setViewport({ width: comparison ? 1080 : 720, height: 900, deviceScaleFactor: 3 });
    const file = join(proofs, direction + ".svg");
    await page.goto(pathToFileURL(file).href);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: join(proofs, direction + ".png") });
    const contents = await readFile(file, "utf8");
    vectorPages.push(`<section class="${comparison ? "comparison" : "poster"}">${contents}</section>`);
  }

  const printPages = async (pages, title, filename) => {
    await page.goto("about:blank");
    await page.setContent(`<!doctype html><html lang="en"><head><meta charset="utf-8">
    <title>${title}</title>
    <style>
      @page poster { size: 720px 900px; margin: 0; }
      @page comparison { size: 1080px 900px; margin: 0; }
      html, body { margin: 0; }
      section { break-after: page; line-height: 0; }
      section:last-child { break-after: auto; }
      .poster { page: poster; }
      .comparison { page: comparison; }
    </style></head><body>${pages.join("")}</body></html>`);
    await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: join(proofs, filename), preferCSSPageSize: true, printBackground: true });
  };
  await printPages(vectorPages.slice(0, 4), "hovr.type pixel family — design proofs", "hovr-type-pixel-specimens.pdf");
  await printPages(vectorPages.slice(4), "TOOS — hovr.type", "toos-specimens.pdf");

  console.log("Exported seven specimen images and two PDFs.");
} finally {
  await browser.close();
}
