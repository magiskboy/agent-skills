#!/usr/bin/env node
/**
 * Render HTML → PDF bằng Playwright (Chromium).
 * Dùng: node render_pdf.js <input.html> <output.pdf>
 *
 * build.py gọi script này khi python-playwright không có. Nếu môi trường
 * cài sẵn Chromium ở một đường dẫn cố định, đặt biến môi trường
 * PW_CHROMIUM_PATH để dùng đúng binary đó.
 */
const { chromium } = require("playwright");
const path = require("path");
const { pathToFileURL } = require("url");

async function main() {
  const [, , inPath, outPath] = process.argv;
  if (!inPath || !outPath) {
    console.error("Dùng: node render_pdf.js <input.html> <output.pdf>");
    process.exit(2);
  }

  const launchOpts = { args: ["--no-sandbox"] };
  if (process.env.PW_CHROMIUM_PATH) {
    launchOpts.executablePath = process.env.PW_CHROMIUM_PATH;
  }

  const browser = await chromium.launch(launchOpts);
  try {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(path.resolve(inPath)).href, {
      waitUntil: "networkidle",
    });
    await page
      .waitForFunction(
        "() => (!document.querySelector('.mermaid') && !document.querySelector('.doc-chart')) || document.documentElement.dataset.renderReady === '1'",
        { timeout: 12000 }
      )
      .catch(() => {});
    await page.pdf({
      path: outPath,
      format: "A4",
      printBackground: true,
      margin: { top: "22mm", bottom: "18mm", left: "18mm", right: "18mm" },
      displayHeaderFooter: true,
      headerTemplate: "<span></span>",
      footerTemplate:
        '<div style="width:100%;text-align:center;font-size:8px;color:#888;">' +
        '<span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    });
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
