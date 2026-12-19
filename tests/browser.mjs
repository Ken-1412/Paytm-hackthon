import { chromium } from "playwright";
import assert from "node:assert/strict";
import AxeBuilder from "@axe-core/playwright";
const browser = await chromium.launch({
  channel: "chrome",
  args: [
    "--use-fake-device-for-media-stream",
    "--use-fake-ui-for-media-stream",
  ],
});
const origin = "http://127.0.0.1:" + (process.env.PASSPORT_PORT || 8040);
try {
  const context = await browser.newContext();
  const page = await context.newPage();
  page.setDefaultTimeout(5500);
  const errors = [];
  async function audit(screen) {
    const result = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
      .analyze();
    for (const issue of result.violations)
      errors.push([
        screen,
        issue.id,
        issue.nodes.map((node) => node.target).slice(0, 3),
      ]);
  }
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (msg) => {
    if (msg.type() === "error") errors.push(msg.text());
  });
  await context.route("**/*", (r) =>
    r
      .request()
      .url()
      .startsWith(origin + "/") &&
    !/\/(voice-session|callback)(\?|$)/.test(r.request().url())
      ? r.continue()
      : r.abort(),
  );
  const click = (name) =>
    page.getByRole("button", { name, exact: true }).click();
  const see = (text) =>
    page
      .getByText(text, { exact: true })
      .filter({ visible: true })
      .first()
      .waitFor();
  for (const [width, height] of [
    [360, 800],
    [800, 1340],
    [1440, 900],
    [390, 844],
  ]) {
    await page.setViewportSize({ width, height });
    const shot = async (name) => {
      if (width === 390) await audit(name);
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        name,
      );
      if (width === 390 || width === 1440)
        await page.screenshot({ path: "tests/" + name + width + ".png" });
    };
    await page.goto(origin);
    await page.waitForSelector("fieldset:not([disabled])");
    await page.evaluate(() => document.fonts.ready);
    await shot("home");
    await click("Try a sample");
    if (width === 390) await audit("setup");
    await page.getByRole("checkbox").check();
    await click("Continue");
    if (width === 390) {
      await page.waitForSelector("fieldset:not([disabled])");
      await audit("documents");
    }
    await click("Check documents");
    await see("Check the reference");
    await shot("blocked");
    await page.route("**/health", (r) =>
      r.fulfill({ json: { voice: width === 390, callback: width === 390 } }),
    );
    await click("Talk to Tara");
    await see("Text guide");
    if (width !== 390) await page.getByText(/Voice is offline/).waitFor();
    if (width === 390) {
      await audit("guide");
      assert(await page.getByText("Start microphone").isDisabled());
      await page.evaluate(() => {
        window.originalMic = navigator.mediaDevices.getUserMedia;
        navigator.mediaDevices.getUserMedia = async () => {
          throw new DOMException("Denied", "NotAllowedError");
        };
      });
      await page.getByRole("combobox").selectOption("hi");
      await page.getByRole("checkbox").first().check();
      assert(await page.getByText("Start microphone").isDisabled());
      await page.getByRole("checkbox").last().check();
      await click("Start microphone");
      await page
        .getByRole("alert")
        .filter({ hasText: /माइक्रोफ़ोन/ })
        .waitFor();
      await see("Text guide");
      await page
        .locator(".speech[lang=hi]")
        .filter({ hasText: /पहले छात्र संख्या/ })
        .first()
        .waitFor();
      await page.evaluate(() => {
        navigator.mediaDevices.getUserMedia = window.originalMic;
      });
      await page.routeWebSocket("wss://example.invalid/mock", (socket) => {
        setTimeout(
          () =>
            socket.send(
              JSON.stringify({
                event: "last_system_message",
                media: { payload: "Sample caption" },
              }),
            ),
          150,
        );
      });
      await page.route("**/voice-session", (route) => {
        const body = route.request().postDataJSON();
        assert(
          body.retentionReviewed && body.voiceConsent && body.language === "hi",
        );
        return route.fulfill({
          json: { ws_url: "wss://example.invalid/mock" },
        });
      });
      await page.getByRole("checkbox").last().check();
      await click("Start microphone");
      await see("Active");
      await see("Tara · Sample caption");
      await click("Mute");
      await click("Unmute");
      await click("End");
      await see("Text guide");
      assert.equal(await page.getByText(/Sample caption/).count(), 0);
      assert(await page.getByText("Start microphone").isDisabled());
      await page.unroute("**/voice-session");
      let attempts = 0;
      await page.route("**/callback", (r) => {
        attempts++;
        const b = r.request().postDataJSON();
        assert(
          b.ownNumberConsent &&
            b.retentionReviewed &&
            b.number === "+12025550123" &&
            b.language === "en",
        );
        return r.fulfill({
          json: { status: "dispatched", phrase: "Silver Lake" },
        });
      });
      await page.getByRole("combobox").selectOption("en");
      await click("☎ Call my phone");
      const input = page.getByRole("textbox");
      await input.fill("123");
      assert(await page.getByText("Review callback").isDisabled());
      await input.fill("+1 202 555 0123");
      await click("Review callback");
      await page.getByRole("checkbox").first().check();
      assert(await page.getByText(/Call me now/).isDisabled());
      await page.getByRole("checkbox").last().check();
      await audit("callback");
      assert.equal(attempts, 0);
      await page.getByRole("button", { name: /Call me now/ }).click();
      await see("Silver Lake");
      assert.equal(attempts, 1);
      await page.screenshot({ path: "tests/callback390.png" });
      await click("Back to guide");
      await page.unroute("**/callback");
    }
    await click("Close ×");
    await page.unroute("**/health");
    await click("Replace fee notice");
    await click("Use corrected sample");
    await see("Documents agree");
    await click("Compare routes");
    await see("₹5,71,800");
    await shot("compare");
    if (width === 390) {
      const second = await page.context().newPage();
      await second.goto(origin);
      await second.getByRole("button", { name: "Resume last case" }).click();
      await second.getByRole("button", { name: "Choose Kite" }).waitFor();
      await click("Choose Cedar");
      await second
        .getByText(/Updated in another tab/)
        .waitFor({ timeout: 5000 });
      await second.getByText("Review details").waitFor({ timeout: 5000 });
      await second.getByRole("button", { name: "← Back" }).click();
      await second.getByRole("button", { name: "← Back" }).click();
      await second.getByRole("button", { name: "← Back" }).click();
      await second.getByRole("button", { name: "Remove" }).last().click();
      await see("Your documents");
      assert.equal(await page.getByText("Submit for demo review").count(), 0);
      await second.close();
      await page
        .locator('input[type="file"]')
        .nth(1)
        .setInputFiles("fixtures/1/invoice.txt");
      await click("Check documents");
      await click("Compare routes");
    }
    await click("Choose Cedar");
    if (width === 390) {
      await see("Review details");
      await audit("review");
    }
    await page.getByRole("checkbox").check();
    await click("Submit for demo review");
    await see("Submitted for simulated review");
    if (width === 390) await audit("record");
    await page.reload();
    await click("Resume last case");
    await see("Download review PDF");
    const download = page.waitForEvent("download");
    await page.getByText("Download review PDF").click();
    assert.equal(await (await download).failure(), null);
    page.once("dialog", (d) => d.accept());
    await click("Delete case");
    await see("Case history");
    console.log(width, "passed");
  }
  assert.deepEqual(errors, []);
} finally {
  await browser.close();
}
