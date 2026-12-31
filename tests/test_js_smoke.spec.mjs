import { chromium } from "playwright";

const baseUrl = process.env.BASE_URL || "http://127.0.0.1:5000";
const failures = [];

function check(condition, message) {
  if (!condition) failures.push(message);
}

async function waitFor(locator, options, path, description) {
  try {
    await locator.waitFor(options);
  } catch (error) {
    throw new Error(`${path}: ${description}: ${error.message}`);
  }
}

// With scripts off, these two routes rely on the critical sheet indefinitely.
async function checkSkipLink(context, path, firstHref) {
  const tab = await context.newPage();
  try {
    // With scripts off, DOMContentLoaded can precede the critical stylesheet.
    await tab.goto(`${baseUrl}${path}`, { waitUntil: "load" });
    const skip = tab.locator('a.skip-link[href="#main"]');
    const clipped = () => skip.evaluate((link) => {
      const box = link.getBoundingClientRect();
      return box.width <= 1 && box.height <= 1 && getComputedStyle(link).clip !== "auto";
    });
    check(await tab.evaluate(() => {
      const critical = document.querySelector('link[href^="/assets/css/critical-hero.css"]');
      const theme = document.querySelector("link[data-deferred-styles]");
      return Boolean(critical?.sheet) && theme?.media === "not all";
    }), `${path}: expected critical styles with the full theme deferred`);
    check(await clipped(), `${path}: skip link should be hidden at rest`);
    await tab.keyboard.press("Tab");
    const visible = await skip.evaluate((link) => {
      const style = getComputedStyle(link);
      const range = document.createRange();
      range.selectNodeContents(link);
      const text = range.getBoundingClientRect();
      const inside = (r) => r.width > 1 && r.height > 1 && r.top >= 0 && r.left >= 0 &&
        r.right <= document.documentElement.clientWidth && r.bottom <= innerHeight;
      return document.activeElement === link && style.clip === "auto" &&
        style.visibility === "visible" && Number(style.opacity) > 0 &&
        inside(link.getBoundingClientRect()) && inside(text) &&
        link.contains(document.elementFromPoint(text.x + text.width / 2, text.y + text.height / 2));
    });
    check(visible, `${path}: first Tab must reveal Skip to content without JavaScript`);
    if (!visible) return;

    await tab.keyboard.press("Enter");
    await waitFor(tab.locator("main#main:target"), { state: "attached", timeout: 3000 },
      path, "Skip to content did not target main");
    check(await clipped(), `${path}: skip link stayed visible after activation`);
    await tab.keyboard.press("Tab");
    check(await tab.evaluate((href) => {
      const first = document.querySelector("main#main a[href]");
      return document.activeElement === first && first.getAttribute("href") === href;
    }, firstHref), `${path}: Tab after skipping must reach the first content link (${firstHref})`);
  } finally {
    await tab.close();
  }
}

async function checkNextChapter(context) {
  const tab = await context.newPage();
  const path = "/whats-next/?from=portfolio";
  try {
    // At the first desktop width, the sticky navigation wraps above the story.
    await tab.setViewportSize({ width: 769, height: 900 });
    await tab.emulateMedia({ reducedMotion: "reduce" });
    await tab.goto(`${baseUrl}${path}`, { waitUntil: "load" });
    let reloaded = false;
    tab.on("request", (request) => {
      if (request.isNavigationRequest() && request.frame() === tab.mainFrame()) reloaded = true;
    });
    await tab.locator(".site-specials-link").press("Enter");
    await waitFor(tab.locator("#transition-story:focus"), { state: "visible", timeout: 3000 },
      path, "Next chapter should focus the transition story");
    check(!reloaded && tab.url() === `${baseUrl}${path}#transition-story`,
      "Next chapter should keep the current document and query");
    check(await tab.locator("#era-heading").evaluate((heading) => {
      const box = heading.getBoundingClientRect();
      return box.top >= document.querySelector(".site-header").getBoundingClientRect().bottom &&
        box.bottom <= innerHeight;
    }), "Next chapter should show the story heading below the sticky header");
    await tab.keyboard.press("Tab");
    check(await tab.locator("#transition-story a[href]").first().evaluate(
      (link) => link.matches(":focus-visible")
    ), "Next chapter: Tab should continue to the first link in the story");
  } finally {
    await tab.close();
  }
}

async function checkContactNotice(context) {
  const tab = await context.newPage();
  const path = "/contact/";
  try {
    await tab.goto(`${baseUrl}${path}`, { waitUntil: "load" });
    const notice = tab.locator(".capability-transition");
    await notice.getByRole("link", { name: "Read the transition update" }).focus();
    await tab.keyboard.press("Tab");
    const talk = notice.getByRole("link", { name: "Talk with Jamie" });
    if (!await talk.evaluate((link) => link.matches(":focus-visible") && link.origin === location.origin)) {
      throw new Error("Contact notice: Tab should reach the local Talk with Jamie link");
    }
    await tab.keyboard.press("Enter");
    await waitFor(tab.locator("section#reach-out:target"), { state: "attached", timeout: 3000 },
      path, "Talk with Jamie did not target the direct contact section");
    await tab.keyboard.press("Tab");
    check(await tab.locator('#reach-out a[href^="mailto:"]:focus-visible').isVisible(),
      "Contact notice: the next Tab should reach the email link");
  } finally {
    await tab.close();
  }
}

// At 768px the shared desktop dropdown and the mobile menu both match.
// Hold the stylesheet response so a fast connection cannot skip the first check.
async function checkContactFocus(context, path) {
  const tab = await context.newPage();
  let release;
  const pending = new Promise((resolve) => { release = resolve; });
  try {
    await tab.setViewportSize({ width: 768, height: 1024 });
    await tab.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== new URL(baseUrl).origin) return route.abort();
      if (url.pathname === "/assets/css/theme.css") await pending;
      await route.continue();
    });
    await tab.goto(`${baseUrl}${path}`, { waitUntil: "domcontentloaded" });
    await tab.locator(".nav-toggle").press("Enter");
    await waitFor(tab.locator('#navigation a[href="/#main"]:focus'), { state: "attached", timeout: 3000 },
      path, "Menu did not move focus to its first link");
    await tab.locator("#navigation").evaluate(async (nav) => {
      await Promise.allSettled(nav.getAnimations().map((animation) => animation.finished));
    });

    const contact = tab.locator('#navigation .submenu a[href="/contact/"]');
    for (let i = 0; i < 12 && !await contact.evaluate((a) => a.matches(":focus")); i++) {
      await tab.keyboard.press("Tab");
    }
    const contactVisible = (requireFocus) => contact.evaluate((a, focused) => {
      const range = document.createRange();
      range.selectNodeContents(a);
      const text = range.getBoundingClientRect();
      const hit = document.elementFromPoint(text.x + text.width / 2, text.y + text.height / 2);
      const style = getComputedStyle(a);
      return (!focused || a.matches(":focus-visible")) &&
        style.visibility === "visible" && Number(style.opacity) > 0 &&
        text.width > 0 && text.height > 0 && text.left >= 0 && text.right <= document.documentElement.clientWidth &&
        text.top >= 0 && text.bottom <= innerHeight && a.contains(hit);
    }, requireFocus);
    check(await tab.evaluate(() =>
      Boolean(document.querySelector('link[href^="/assets/css/critical-hero.css"]')?.sheet) &&
      document.querySelector("link[data-deferred-styles]")?.media === "not all"
    ), `${path}: expected the critical sheet before theme activation`);
    check(await contactVisible(true), `${path}: Contact must be visible and focused before theme activation at 768px`);
    release();
    await tab.waitForFunction(() => {
      const link = document.querySelector("link[data-deferred-styles]");
      return link?.media === "all" && link.sheet?.cssRules.length;
    });
    check(await contactVisible(true), `${path}: Contact lost visible focus after theme activation at 768px`);
    for (let i = 0; i < 3; i++) await tab.keyboard.press("Shift+Tab");
    check(await tab.locator('#navigation a[href="/how-askjamie-works/"]:focus').count() === 1,
      `${path}: Shift+Tab must reach How it works via Universe and About`);
    check(await contactVisible(false), `${path}: Contact must remain available outside the About group`);
    await tab.keyboard.press("Escape");
    check(await tab.locator('.nav-toggle[aria-expanded="false"]:focus').count() === 1,
      `${path}: Escape must return focus to the menu button`);
  } finally {
    release();
    await tab.close();
  }
}

// Search takes focus out of the About dropdown. Closing it should restore
// the saved link, or the menu button if a resize collapsed navigation.
async function checkSearchReturn(context) {
  const tab = await context.newPage();
  const press = (key) => tab.keyboard.press(key);
  const contact = tab.locator('#navigation .submenu a[href="/contact/"]');
  const toggle = tab.locator(".nav-toggle");
  const openSearch = async (key) => {
    await press(key);
    await waitFor(tab.locator(".okh-search-input:focus"), { state: "visible", timeout: 3000 },
      "/", "Search did not take focus");
  };
  try {
    await tab.setViewportSize({ width: 1280, height: 960 });
    await tab.goto(baseUrl, { waitUntil: "load" });
    await tab.locator('#navigation a[href="/about/"]').focus();
    await press("Tab");
    await press("Tab");
    check(await contact.evaluate((a) => a.matches(":focus-visible")), "Tab must reach Contact before Search");
    await openSearch("ControlOrMeta+k");
    await press("Escape");
    check(await contact.evaluate((a) => a.matches(":focus-visible")), "Search must return focus to desktop Contact");
    await press("Tab");
    check(await tab.locator('#navigation a[href="/legal/"]:focus-visible').count() === 1,
      "Tab after closing Search from Contact must reach Legal");

    await tab.setViewportSize({ width: 768, height: 960 });
    await tab.locator("#navigation[inert]").waitFor({ state: "attached" });
    await toggle.press("Enter");
    await tab.locator("#navigation a:focus").waitFor({ state: "visible" });
    await contact.focus();
    await openSearch("/");
    await press("Escape");
    check(await contact.evaluate((a) => a.matches(":focus-visible")), "First Escape must return to mobile Contact");
    await press("Escape");
    check(await toggle.evaluate((b) => b.matches(':focus[aria-expanded="false"]')),
      "Second Escape must close navigation and focus the menu button");

    await openSearch("/");
    await tab.setViewportSize({ width: 769, height: 960 });
    await tab.locator("#navigation:not([inert])").waitFor({ state: "attached" });
    await press("Escape");
    check(await tab.locator(".okh-search-trigger:focus-visible").count() === 1,
      "Search must recover focus when its menu button disappears");
    await tab.locator('#navigation a[href="/about/"]').focus();
    await openSearch("/");
    await tab.setViewportSize({ width: 768, height: 960 });
    await tab.locator("#navigation[inert]").waitFor({ state: "attached" });
    await tab.locator(".okh-search-close").click();
    check(await toggle.evaluate((b) => b.matches(":focus")), "Closing Search must avoid collapsed navigation");
  } finally {
    await tab.close();
  }
}

// A visitor can use the page before the deferred script or the index arrives.
async function checkSearchStartup(context, action) {
  const tab = await context.newPage();
  const field = tab.locator("#search-page-input");
  const link = tab.locator('a.site-specials-link[href="/whats-next/"]');
  const holdScript = action === "type";
  const resource = holdScript ? "/assets/js/app.js" : "/assets/data/search-index.json";
  const url = new URL("/search/", baseUrl);
  if (action === "filter") url.searchParams.set("cat", "Lens System");
  let release;
  const pending = new Promise((resolve) => { release = resolve; });
  try {
    await tab.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (url.origin !== new URL(baseUrl).origin) return route.abort();
      if (url.pathname === resource) await pending;
      await route.continue();
    });
    const requested = tab.waitForRequest((r) => new URL(r.url()).pathname === resource);
    await Promise.all([requested, tab.goto(url.href, { waitUntil: "commit" })]);
    if (holdScript || action === "filter") {
      await field.fill("Lens");
    } else {
      await link.focus();
      if (action === "dialog") {
        await tab.keyboard.press("ControlOrMeta+k");
        await tab.locator(".okh-search-input:focus").waitFor({ state: "visible" });
      }
    }
    release();
    await tab.locator("#search-categories button").first().waitFor({ state: "attached" });
    if (holdScript || action === "filter") {
      check(await field.inputValue() === "Lens" && await tab.locator("#search-results a").count() > 0,
        `Search must retain early input and show matching results after ${action}`);
      if (action === "filter") {
        check(new URL(tab.url()).searchParams.get("cat") === "Lens System" &&
          await tab.locator('#search-categories [data-cat="Lens System"][aria-pressed="true"]').count() === 1,
          "Editing while the index loads must preserve the requested category");
      }
      return;
    }
    if (action === "dialog") {
      await tab.keyboard.type("Lens");
      check(await tab.locator(".okh-search-input").inputValue() === "Lens" &&
        await field.inputValue() === "" && !new URL(tab.url()).searchParams.has("q"),
        "The Search dialog must keep typing out of the background page and URL");
      await tab.keyboard.press("Escape");
    }
    check(await link.evaluate((a) => a.matches(":focus")),
      `Search must leave focus on the update link after ${action === "dialog" ? "Escape" : "index load"}`);
  } finally {
    release();
    await tab.close();
  }
}

async function checkSearchResults(context, overlay) {
  const tab = await context.newPage();
  const path = overlay ? "/" : "/search/";
  const field = tab.locator(overlay ? ".okh-search-input" : "#search-page-input");
  const results = tab.locator(overlay ? ".okh-search-results a.okh-search-result" : "#search-results a.okh-search-result");
  try {
    await tab.goto(new URL(path, baseUrl).href, { waitUntil: "load" });
    if (overlay) await tab.keyboard.press("ControlOrMeta+k");
    await waitFor(tab.locator(overlay ? ".okh-search-input:focus" : "#search-page-input:focus"),
      { state: "visible", timeout: 5000 }, path, "Search field did not take focus");
    await field.fill("enterprise");
    await waitFor(results.nth(1), { state: "visible", timeout: 5000 }, path, "Expected multiple results");
    const first = await results.first().evaluate((link) => link.href);
    if (new URL(first).origin !== new URL(baseUrl).origin) throw new Error("Expected a local Search result");
    const checkSelection = async (index) => {
      const matches = await results.evaluateAll((links, i) =>
        links[i].matches(":focus-visible") &&
        links.every((link, j) => (link.dataset.active === "true") === (i === j)), index);
      check(matches, `${path}: only the focused Search result ${index + 1} should be highlighted`);
    };

    await tab.keyboard.press("ArrowDown");
    await checkSelection(0);
    await tab.keyboard.press("ArrowDown");
    await checkSelection(1);
    await field.focus();
    check(await results.first().getAttribute("data-active") === "true",
      `${path}: returning to the Search field should restore the top result`);
    await tab.keyboard.press("ArrowDown");
    await tab.keyboard.press("ArrowUp");
    check(await field.evaluate((input) => input.matches(":focus")), `${path}: ArrowUp should return to Search`);
    await tab.keyboard.press("Enter");
    await tab.waitForURL(first, { waitUntil: "commit", timeout: 5000 });
  } finally {
    await tab.close();
  }
}

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext();
const page = await context.newPage();
const brandRequests = [];
page.on("request", (request) => {
  if (request.url().includes("/assets/js/askjamie-analytics.js")) brandRequests.push(request.url());
});
page.on("pageerror", (error) => failures.push(`uncaught browser error: ${error.message}`));
page.on("requestfailed", (request) => {
  const failure = request.failure();
  if (failure?.errorText === "net::ERR_ABORTED") return;
  failures.push(
    `request failed: ${request.url()}${failure ? ` (${failure.errorText})` : ""}`
  );
});
page.on("console", (message) => {
  if (message.type() === "error") {
    failures.push(`browser console error: ${message.text()}`);
  }
});

try {
  const universePath = "/universe/";
  try {
    await page.goto(`${baseUrl}${universePath}`, { waitUntil: "domcontentloaded" });
  } catch (error) {
    throw new Error(`${universePath}: ${error.message}`);
  }
  await waitFor(page.locator(".askjamie-mermaid-shell svg").first(), {
    state: "attached",
    timeout: 15000,
  }, universePath, "Mermaid SVG did not load");
  check(
    (await page.locator(".askjamie-mermaid-shell svg").count()) > 0,
    "Universe Mermaid diagram did not render an SVG"
  );
  check(
    await page.locator('.askjamie-hero--universe [data-mermaid-failure-status]').textContent() === "" &&
      (await page.locator('.askjamie-hero--universe [data-mermaid-failure-status]').getAttribute("class"))
        .split(/\s+/).includes("sr-only"),
    "Universe failure status should remain empty and visually hidden after a successful Mermaid render"
  );

  await checkContactFocus(context, universePath);
  await checkContactFocus(context, "/lens-system/okhp3-brandguard/");
  await checkSearchReturn(context);
  await checkSearchResults(context, false);
  await checkSearchResults(context, true);
  for (const action of ["link", "dialog", "type", "filter"]) await checkSearchStartup(context, action);

  const noJsContext = await browser.newContext({ javaScriptEnabled: false });
  await checkNextChapter(context);
  await checkNextChapter(noJsContext);
  await checkContactNotice(context);
  await checkContactNotice(noJsContext);
  await checkSkipLink(noJsContext, universePath, "/");
  await checkSkipLink(noJsContext, "/lens-system/okhp3-brandguard/", "/whats-next/");
  const noJsPage = await noJsContext.newPage();
  await noJsPage.goto(`${baseUrl}${universePath}`, { waitUntil: "domcontentloaded" });
  check(
    await noJsPage.locator(".mermaid-noscript").isVisible(),
    "Universe static fallback is not visible without JavaScript"
  );
  const noJsStatus = noJsPage.locator(
    '.askjamie-hero--universe [data-mermaid-failure-status]'
  );
  check(
    await noJsStatus.textContent() === "" &&
      await noJsStatus.getAttribute("role") === "status" &&
      await noJsStatus.getAttribute("aria-live") === "polite" &&
      !(await noJsStatus.evaluate((node) => node.hasAttribute("hidden"))) &&
      (await noJsStatus.getAttribute("class")).split(/\s+/).includes("sr-only") &&
      await noJsStatus.evaluate((node) => getComputedStyle(node).display !== "none"),
    "Universe failure status should be an initially empty, exposed polite live region"
  );
  check(
    (await noJsPage.locator('.mermaid-noscript a[href="/contact/"]').count()) === 1,
    "Universe static fallback is missing its contact link"
  );
  await noJsContext.close();

  const renderFailurePage = await context.newPage();
  await renderFailurePage.route("**/*", (route) => {
    const requestUrl = new URL(route.request().url());
    if (requestUrl.pathname === "/assets/vendor/mermaid/mermaid.esm.min.mjs") {
      return route.fulfill({
        status: 200,
        contentType: "text/javascript",
        body: 'export default { initialize() {}, run() { return new Promise((resolve, reject) => { window.__triggerMermaidFailure = () => reject(new Error("simulated render failure")); }); } };',
      });
    }
    if (/fonts\.(gstatic|googleapis)\.com|google-analytics\.com|googletagmanager\.com/.test(requestUrl.hostname)) {
      return route.abort();
    }
    return route.continue();
  });
  await renderFailurePage.goto(`${baseUrl}${universePath}`, { waitUntil: "domcontentloaded" });
  const renderFailureStatus = renderFailurePage.locator(
    '.askjamie-hero--universe [data-mermaid-failure-status]'
  );
  const universeNavLinks = renderFailurePage.locator(
    ".askjamie-hero--universe .link-list a"
  );
  await renderFailurePage.waitForFunction(
    () => typeof window.__triggerMermaidFailure === "function"
  );
  await universeNavLinks.nth(0).focus();
  check(
    await universeNavLinks.nth(0).evaluate((node) => document.activeElement === node),
    "Universe navigation link could not receive keyboard focus before render failure"
  );
  await renderFailurePage.evaluate(() => window.__triggerMermaidFailure());
  await renderFailurePage.waitForFunction(() => {
    const status = document.querySelector(
      '.askjamie-hero--universe [data-mermaid-failure-status]'
    );
    return status?.textContent.includes("could not be displayed") &&
      !status.classList.contains("sr-only");
  }, { timeout: 15000 });
  check(
    (await renderFailureStatus.textContent()).includes("could not be displayed") &&
      await renderFailureStatus.getAttribute("role") === "status" &&
      await renderFailureStatus.getAttribute("aria-live") === "polite" &&
      !(await renderFailureStatus.getAttribute("class")).split(/\s+/).includes("sr-only"),
    "Universe render failure did not show an accessible unavailable status"
  );
  check(
    await universeNavLinks.count() === 3 &&
      await universeNavLinks.evaluateAll((links) => links.every((link) => {
        const style = getComputedStyle(link);
        return link instanceof HTMLAnchorElement &&
          link.href &&
          style.display !== "none" &&
          style.visibility !== "hidden";
      })),
    "Universe navigation links should remain present and visible after render failure"
  );
  check(
    await universeNavLinks.nth(0).evaluate((node) => document.activeElement === node),
    "Universe render failure moved focus away from the focused navigation link"
  );
  await renderFailurePage.keyboard.press("Tab");
  check(
    await universeNavLinks.nth(1).evaluate((node) => document.activeElement === node),
    "Universe navigation links are not reachable in keyboard order after render failure"
  );
  await renderFailurePage.keyboard.press("Tab");
  check(
    await universeNavLinks.nth(2).evaluate((node) => document.activeElement === node),
    "Universe navigation links are not reachable in keyboard order after render failure"
  );
  check(
    await renderFailurePage.locator(
      ".askjamie-hero--universe .mermaid[data-universe-ready='1']"
    ).count() === 0,
    "Universe render failure incorrectly reported the diagram as ready"
  );
  await renderFailurePage.close();

  try {
    await page.goto(baseUrl, { waitUntil: "domcontentloaded" });
  } catch (error) {
    throw new Error("/: " + error.message);
  }
  const searchTrigger = page.locator(".okh-search-trigger");
  await waitFor(searchTrigger, { state: "visible", timeout: 5000 }, "/", "Search trigger unavailable");
  check(await page.locator('[data-transition-dialog], [data-transition-open]').count() === 0, 'Retirement dialog or opener remains on the homepage');
  await searchTrigger.click();
  const overlay = page.locator(".okh-search-overlay");
  await waitFor(overlay, { state: "visible", timeout: 5000 }, "/", "Search overlay unavailable");
  const searchInput = overlay.locator(".okh-search-input");
  await searchInput.fill("BrandGuard");
  check(
    (await searchInput.inputValue()) === "BrandGuard",
    "Search overlay input did not accept keyboard text"
  );
  check(
    (await overlay.getAttribute("data-open")) === "true",
    "Search overlay did not open"
  );
  await page.keyboard.press("Escape");
  check(await searchTrigger.evaluate((button) => button.matches(":focus")), "Search must return to its opener");

  // Exercise a formerly blocking app page and prove the brand module runs
  // once, after the app, through its fingerprinted dynamic import.
  // Public pages no longer link to retired GPTs, so the gpt_click handler is
  // checked against a link added to this response only.
  const analyticsRoute = `${baseUrl}/lens-system/resume-representative/`;
  await page.route(analyticsRoute, async (route) => {
    const response = await route.fetch();
    const body = await response.text();
    check(!body.includes("chatgpt.com/g/"), "The published page must not link to a retired GPT");
    await route.fulfill({
      response,
      body: body.replace("</main>", '<a href="https://chatgpt.com/g/analytics-fixture">Fixture</a></main>'),
    });
  });
  brandRequests.length = 0;
  await page.goto(analyticsRoute, { waitUntil: "domcontentloaded" });
  await page.waitForFunction(() => typeof window.askJamieTrack === "function");
  check(brandRequests.length === 1 && /\?v=[a-f0-9]{8}$/.test(brandRequests[0]),
    "Brand analytics must load once through its content fingerprint");
  check(await page.locator('script[src*="/assets/js/app.js"]').evaluate((script) => script.defer),
    "Shared app must use defer");
  const trackedEvents = await page.evaluate(() => {
    const events = [];
    window.gtag = (...args) => events.push(args);
    const link = document.querySelector('a[href*="chatgpt.com/g/"]');
    link.addEventListener("click", (event) => event.preventDefault(), { once: true });
    link.click();
    return events;
  });
  check(trackedEvents.filter((args) => args[0] === "event" && args[1] === "gpt_click").length === 1,
    "A GPT click must produce exactly one existing analytics event");
  await page.unroute(analyticsRoute);

  const aboutPath = "/about/";
  for (const colorScheme of ["light", "dark"]) {
    const schemeContext = await browser.newContext({ colorScheme });
    await schemeContext.addInitScript(() => {
      if (localStorage.getItem("askjamie-color-scheme") === null) {
        localStorage.setItem("askjamie-color-scheme", "light");
      }
    });
    const schemePage = await schemeContext.newPage();
    await schemePage.goto(`${baseUrl}${aboutPath}`, { waitUntil: "domcontentloaded" });
    const schemeToggle = schemePage.locator(".glee-color-toggle");
    await waitFor(schemeToggle, { state: "visible", timeout: 5000 }, aboutPath, "Color-scheme toggle unavailable");
    check(await schemePage.locator("html").getAttribute("data-theme") === "light", "AskJamie must keep data-theme light");
    check(await schemePage.locator("html").getAttribute("data-color-scheme") === "light", "Stored light scheme was not applied before paint");
    const lightBody = await schemePage.locator("body").evaluate((el) => getComputedStyle(el).backgroundColor);
    const lightFooter = await schemePage.locator(".site-footer").evaluate((el) => getComputedStyle(el).backgroundColor);
    await schemeToggle.click();
    check(await schemePage.locator("html").getAttribute("data-color-scheme") === "dark", "Toggle did not apply dark scheme");
    const darkBody = await schemePage.locator("body").evaluate((el) => getComputedStyle(el).backgroundColor);
    const darkFooter = await schemePage.locator(".site-footer").evaluate((el) => getComputedStyle(el).backgroundColor);
    check(lightBody !== darkBody || lightFooter !== darkFooter, `Visible scheme did not change under ${colorScheme} OS preference`);
    await schemePage.reload({ waitUntil: "domcontentloaded" });
    check(await schemePage.locator("html").getAttribute("data-color-scheme") === "dark", "Dark preference did not persist across reload");
    await schemePage.locator(".glee-color-toggle").click();
    check(await schemePage.locator("html").getAttribute("data-color-scheme") === null, "Auto scheme did not remove the explicit attribute");
    await schemeContext.close();
  }
} catch (error) {
  failures.push(error.message);
} finally {
  await browser.close();
}

if (failures.length) {
  console.error("JavaScript smoke tests failed:");
  failures.forEach((failure) => console.error(`  - ${failure}`));
  process.exit(1);
}

console.log("JavaScript smoke tests passed: Mermaid, search overlay, dark mode, deferred app, and fingerprinted analytics without duplicate events.");
