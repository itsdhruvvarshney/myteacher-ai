import { chromium, expect } from "@playwright/test";
import { AxeBuilder } from "@axe-core/playwright";
import { randomUUID } from "node:crypto";
import assert from "node:assert/strict";

const base = "http://localhost:" + (process.env.WEB_PORT || "5173");
const issuer = "http://localhost:" + (process.env.IDP_PORT || "8080");
const api = "http://localhost:" + (process.env.API_PORT || "8000") + "/api/v1";
const account = randomUUID() + "@example.org";
const password = randomUUID();
const browser = await chromium.launch({
  channel: process.env.CHROME_CHANNEL,
  headless: true,
});
let stage = "initialization";
try {
  const context = await browser.newContext({
    viewport: { width: 360, height: 800 },
  });
  const page = await context.newPage();
  page.on("response", (r) => {
    if (r.url().startsWith(api) && r.status() >= 400 && r.status() !== 401)
      console.log("API error", new URL(r.url()).pathname, r.status());
  });
  page.setDefaultTimeout(15000);
  const role = (kind, name) => page.getByRole(kind, { name, exact: true });
  const check = async (name) => {
    await page.waitForLoadState("load");
    const { violations } = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    if (violations.length)
      console.log(
        name,
        violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
      );
    assert.equal(violations.length, 0);
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    console.log(name, "axe and layout passed");
  };
  stage = "login";
  await page.goto(base);
  await expect(role("heading", "Welcome back")).toBeVisible();
  await check("login");
  await role("link", "Create an account").press("Enter");
  await expect(role("heading", "Create an account")).toBeVisible();
  await check("registration");
  stage = "eligibility";
  const adult = role("checkbox", "I’m 18 or older");
  await adult.press("Space");
  await page.keyboard.press("Tab");
  await expect(role("button", "Continue to registration")).toBeFocused();
  await page.keyboard.press("Enter");
  stage = "identity provider";
  await role("link", "Register").waitFor();
  assert.equal(new URL(page.url()).origin, issuer);
  await role("link", "Register").click();
  await role("textbox", "Email").fill(account);
  await page.locator("#password").fill(password);
  await page.locator("#password-confirm").fill(password);
  await page.locator("#firstName").fill("Synthetic");
  await page.locator("#lastName").fill("Student");
  stage = "registration callback";
  await role("button", "Register").click();
  await page.waitForURL(base + "/onboarding");
  await expect(role("heading", "How do you learn?")).toBeVisible();
  await check("onboarding");
  stage = "save";
  await page.getByLabel("Field of study").fill("Physics");
  await page.getByLabel("Education level").fill("Undergraduate");
  await page.getByLabel("Learning language").selectOption("hinglish");
  await page.getByLabel("Interface language").selectOption("english");
  await page.getByLabel("Explanation depth").selectOption("detailed");
  await page.getByLabel("Text size").selectOption("large");
  await page.getByLabel("Reduce motion").check();
  await role("button", "Save and continue").click();
  await page.waitForURL(base + "/dashboard");
  await page.reload();
  await expect(page.getByText("Physics", { exact: true })).toBeVisible();
  await expect(page.getByText("hinglish", { exact: true })).toBeVisible();
  await check("dashboard");
  await page.setViewportSize({ width: 1280, height: 850 });
  await role("link", "Edit profile").click();
  await expect(page.getByLabel("Reduce motion")).toBeChecked();
  await page.getByLabel("Field of study").fill("Astrophysics");
  await page.getByLabel("Interface language").selectOption("hindi");
  await role("button", "Save and continue").click();
  await expect(role("heading", "मेरी पढ़ाई")).toBeVisible();
  await check("Hindi dashboard");
  stage = "sign-out";
  const second = await context.newPage();
  await second.goto(base + "/dashboard");
  await expect(second.getByText("Astrophysics", { exact: true })).toBeVisible();
  await role("button", "साइन आउट").click();
  await page.waitForURL(base + "/login");
  await expect(
    second.getByRole("heading", { name: "Welcome back" }),
  ).toBeVisible();
  await second.close();
  assert.equal((await context.request.get(api + "/session")).status(), 401);
  await page.goto(base + "/dashboard");
  await expect(role("heading", "Welcome back")).toBeVisible();
  stage = "returning sign-in";
  await role("button", "Sign in").click();
  await page.locator("#password").waitFor();
  assert.equal(new URL(page.url()).origin, issuer);
  const username = page.locator("#username");
  if ((await username.isVisible()) && (await username.isEditable()))
    await username.fill(account);
  stage = "password entry";
  await page.locator("#password").fill(password);
  await page.locator("#password").press("Enter");
  stage = "returning callback";
  await page.waitForURL(base + "/dashboard");
  await expect(page.getByText("Astrophysics", { exact: true })).toBeVisible();
  await expect(role("heading", "मेरी पढ़ाई")).toBeVisible();
  await role("button", "साइन आउट").click();
  await page.waitForURL(base + "/login");
  console.log(
    "PASS registration, OIDC, profile, preferences, refresh, logout, protected route and sign-in",
  );
} catch (error) {
  console.error("Failed stage", stage, error.name);
  const page = browser.contexts()[0]?.pages()[0];
  if (page)
    console.error(
      new URL(page.url()).pathname,
      await page
        .locator("input,button")
        .evaluateAll((els) => els.map((el) => el.id)),
    );
  process.exitCode = 1;
} finally {
  await browser.close();
}
