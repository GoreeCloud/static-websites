"use strict";

// Optional real-browser acceptance: use an already qualified Playwright Core
// installation and browser binaries. No downloads, production requests or credentials.
const { chromium, firefox, webkit } = require("playwright-core");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const http = require("node:http");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const files = new Map([
  ["/", "index.html"], ["/404.html", "404.html"],
  ["/assets/site.css", "assets/site.css"], ["/assets/theme.js", "assets/theme.js"],
  ["/assets/logo.svg", "assets/logo.svg"], ["/assets/favicon.svg", "assets/favicon.svg"],
  ["/assets/connected-world.svg", "assets/connected-world.svg"],
]);
const types = { ".html": "text/html; charset=utf-8", ".css": "text/css",
  ".js": "text/javascript", ".svg": "image/svg+xml" };
const server = http.createServer((req, res) => {
  const file = files.get(req.url);
  if (req.method !== "GET" || !file) return res.writeHead(404).end();
  res.writeHead(200, {
    "Content-Type": types[path.extname(file)],
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'",
    "Cache-Control": "no-store",
  });
  res.end(fs.readFileSync(path.join(root, file)));
});

const scenarios = [[320,256], [390,300], [844,260], [390,844], [768,844], [1440,900]];
const engines = [
  ["Chromium", chromium, { headless: true, chromiumSandbox: true }],
  ["Firefox", firefox, { headless: true }],
  ["WebKit", webkit, { headless: true }],
];

async function run() {
  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });
  const url = "http://127.0.0.1:" + server.address().port + "/";
  try {
    for (const [engine, type, options] of engines) {
      const browser = await type.launch(options);
      try {
        for (const [width, height] of scenarios) {
          const context = await browser.newContext({ viewport: { width, height }, reducedMotion: "reduce" });
          try {
            await context.route("**/*", route => route.request().url().startsWith(url) ? route.continue() : route.abort());
            const page = await context.newPage();
            page.setDefaultTimeout(5000);
            const errors = [];
            page.on("pageerror", error => errors.push(error.message));
            await page.goto(url);
            const catalog = page.getByRole("link", { name: "Browse the Suite", exact: true });
            assert.equal(await catalog.count(), 1);
            assert.equal(await catalog.getAttribute("href"), "https://github.com/GoreeCloud/goreecloud-suite");
            assert.equal(await catalog.getAttribute("target"), "_blank");
            assert.equal(await catalog.getAttribute("rel"), "noopener noreferrer");
            const box = await catalog.boundingBox();
            assert.ok(box && box.x >= 0 && box.x + box.width <= width, "catalog action fits viewport");
            if (width === 390 && height === 844) {
              // Fulfill the exact public destination locally: no external request or credentials.
              await context.route("https://github.com/GoreeCloud/goreecloud-suite", route => route.fulfill({
                status: 200, contentType: "text/html", body: "<title>Synthetic Suite destination</title>",
              }));
              const [popup] = await Promise.all([page.waitForEvent("popup"), catalog.click()]);
              await popup.waitForLoadState("domcontentloaded");
              assert.equal(popup.url(), "https://github.com/GoreeCloud/goreecloud-suite");
              assert.equal(await popup.evaluate(() => window.opener === null), true);
              assert.equal(page.url(), url);
              await popup.close();
              await context.unroute("https://github.com/GoreeCloud/goreecloud-suite");
            }
            const activeId = () => page.evaluate(() => document.activeElement?.id);
            assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
            await page.locator(".skip-link").focus();
            await page.keyboard.press("Enter");
            await page.waitForFunction(() => location.hash === "#content");
            assert.equal(await activeId(), "content");
            if (width <= 880) {
              const summary = page.locator(".mobile-menu summary");
              const menu = page.locator(".mobile-menu");
              assert.equal(await summary.getAttribute("aria-label"), "Navigation menu");
              await summary.focus();
              await page.keyboard.press("Enter");
              assert.equal(await menu.evaluate(el => el.open), true);
              const geometry = await page.locator(".mobile-nav").evaluate(el => ({
                bottom: el.getBoundingClientRect().bottom, height: innerHeight,
                scrollable: el.scrollHeight > el.clientHeight,
              }));
              assert.ok(geometry.bottom <= geometry.height - 8, "menu extends below viewport");
              assert.equal(geometry.scrollable, height <= 300);
              const last = page.locator(".mobile-nav a").last();
              await last.focus();
              await page.waitForFunction(() => {
                const nav = document.querySelector(".mobile-nav").getBoundingClientRect();
                const link = document.activeElement.getBoundingClientRect();
                return link.top >= nav.top && link.bottom <= nav.bottom && link.bottom <= innerHeight;
              });
              await page.keyboard.press("Escape");
              assert.equal(await menu.evaluate(el => el.open), false);
              assert.equal(await summary.evaluate(el => document.activeElement === el), true);
              await summary.click();
              await page.locator(".mobile-nav a[href='#pillars']").click();
              assert.equal(await menu.evaluate(el => el.open), false);
            } else {
              await page.locator(".main-nav a[href='#pillars']").click();
            }
            await page.waitForFunction(() => location.hash === "#pillars");
            assert.equal(await activeId(), "pillars");
            await page.locator("[data-theme-toggle]").click();
            assert.equal(await page.locator("html").getAttribute("data-gc-theme"), "dark");
            await page.reload();
            assert.equal(await page.locator("html").getAttribute("data-gc-theme"), "dark");
            await page.goto(url + "404.html");
            assert.equal(await page.locator("html").getAttribute("data-gc-theme"), "dark");
            assert.deepEqual(errors, []);
            console.log("PASS", engine, width + "x" + height);
          } finally { await context.close(); }
        }
        const context = await browser.newContext({ viewport: { width: 320, height: 256 }, javaScriptEnabled: false });
        try {
          await context.route("**/*", route => route.request().url().startsWith(url) ? route.continue() : route.abort());
          const page = await context.newPage();
          page.setDefaultTimeout(5000);
          await page.goto(url);
          await page.locator(".mobile-menu summary").click();
          await page.locator(".mobile-nav a[href='#source']").click();
          assert.match(page.url(), /#source$/);
          console.log("PASS", engine, "short viewport native no-JS navigation");
        } finally { await context.close(); }
      } finally { await browser.close(); }
    }
  } finally { await new Promise(resolve => server.close(resolve)); }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
