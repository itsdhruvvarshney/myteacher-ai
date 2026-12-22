import { chromium, expect } from "@playwright/test";
import { AxeBuilder } from "@axe-core/playwright";
import { randomUUID } from "node:crypto";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";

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
  stage = "library";
  const fixtures = JSON.parse(
    execFileSync(
      "docker",
      [
        "compose",
        "run",
        "--rm",
        "--no-deps",
        "-T",
        "migrate",
        "python",
        "tests/samples.py",
      ],
      { cwd: new URL("../../", import.meta.url), encoding: "utf8" },
    ),
  );
  await page.getByRole("link", { name: /My Learning Library/ }).click();
  await expect(page.getByText(/library is empty/)).toBeVisible();
  await check("library");
  for (const ext of ["pdf", "pptx", "ppt"]) {
    stage = "upload " + ext;
    const name = "Sample." + ext;
    const mimeType =
      ext === "pdf"
        ? "application/pdf"
        : ext === "ppt"
          ? "application/vnd.ms-powerpoint"
          : "application/vnd.openxmlformats-officedocument.presentationml.presentation";
    await page.locator("input[type=file]").setInputFiles({
      name,
      mimeType,
      buffer: Buffer.from(fixtures[ext], "base64"),
    });
    await page.getByRole("checkbox", { name: /permission/ }).check();
    await role("button", "Upload document").click();
    await expect(role("heading", name)).toBeVisible({ timeout: 30000 });
    await expect(
      page.getByText("Text extracted · Review visuals", {
        exact: true,
      }),
    ).toBeVisible({
      timeout: 90000,
    });
    const verifyImage = async (position) => {
      const label = (ext === "pdf" ? "Page " : "Slide ") + position;
      const image = page.getByRole("img", {
        name: new RegExp("^" + label + " from"),
      });
      await expect(image).toBeVisible({ timeout: 20000 });
      const [ratio, r, g, b] = await image.evaluate((img, format) => {
        const canvas = document.createElement("canvas");
        canvas.width = 100;
        canvas.height = 100;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, 100, 100);
        return [
          img.naturalWidth / img.naturalHeight,
          ...ctx.getImageData(format === "pdf" ? 80 : 85, 42, 1, 1).data,
        ];
      }, ext);
      assert(Math.abs(ratio - (ext === "pdf" ? 5 / 6 : 4 / 3)) < 0.005);
      assert(
        position === 1 ? r > 190 && b < 60 : b > 190 && r < 60,
        "Source color mismatch: " + [r, g, b],
      );
    };
    await verifyImage(1);
    await page.locator(".study summary").first().click();
    await expect(role("heading", "Source evidence")).toBeVisible();
    await check(ext + " topic");
    await page.locator(".study summary").first().click();
    await role("button", "Zoom in").click();
    await expect(page.getByText("125%")).toBeVisible();
    await role("button", "Zoom out").click();
    await expect(page.getByText("100%", { exact: true })).toBeVisible();
    await role("button", "Zoom in").click();
    await role("button", "Fit to width").click();
    await expect(page.getByText("100%", { exact: true })).toBeVisible();
    await role("button", "Next").click();
    await verifyImage(2);
    const sample = ext === "pdf" ? "Physics example 2" : "Plant example 2";
    await expect(page.getByText(sample, { exact: true })).toBeVisible();
    await expect(page.locator(".paper caption")).toHaveText(
      (ext === "pdf" ? "Page" : "Slide") + " 2 · Table 1",
    );
    if (ext === "pdf")
      await expect(page.getByText("Velocity", { exact: true })).toBeVisible();
    if (ext === "pptx")
      await expect(
        page.getByText("Source image filename · image.png"),
      ).toBeVisible();
    await check(ext + " preview");
    await page.setViewportSize({ width: 1280, height: 850 });
    await check(ext + " desktop preview");
    if (process.env.VIEWER_EVIDENCE) {
      await page
        .locator(".spread")
        .screenshot({ path: process.env.VIEWER_EVIDENCE + "/" + ext + ".png" });
    }
    await page.setViewportSize({ width: 360, height: 800 });
    await page.reload();
    await expect(role("button", "Next")).toBeVisible();
    await verifyImage(1);
    await page
      .locator('nav[aria-label="Source navigation"] select')
      .selectOption("2");
    await verifyImage(2);
    await expect(page.getByText(sample, { exact: true })).toBeVisible();
    await role("button", "Previous").click();
    await verifyImage(1);
    await page.getByText("Manage document").click();
    await page.getByLabel("Display name").fill("Renamed." + ext);
    await role("button", "Rename").click();
    await expect(role("heading", "Renamed." + ext)).toBeVisible();
    await role("button", "Delete document").click();
    await expect(
      page.getByRole("radio", { name: /Delete all related history/ }),
    ).toBeChecked();
    if (ext === "ppt") {
      await check("Deletion choices");
      await page.keyboard.press("Escape");
      await expect(role("button", "Delete document")).toBeFocused();
      await role("button", "Delete document").click();
      await page.getByRole("radio", { name: /Keep only/ }).check();
    }
    await role("button", "Confirm deletion").click();
    await expect(page.getByText(/library is empty/)).toBeVisible();
    console.log(
      "PASS",
      ext,
      "upload, asynchronous preview, navigation, refresh and deletion",
    );
  }
  stage = "text revision";
  await page.locator("input[type=file]").setInputFiles({
    name: "Motion.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("# Motion\n\nSpeed is distance per unit time."),
  });
  await page.getByRole("checkbox", { name: /permission/ }).check();
  await role("button", "Upload document").click();
  await page.locator(".study summary").first().click();
  await expect(page.getByText("Define Speed in your own words.")).toBeVisible();
  await role("button", "Go to paragraph 2 · Block 1").click();
  await expect(page.locator(".paper")).toContainText("Speed is distance");
  await check("TXT source");
  await page.getByText("Manage document").click();
  stage = "Recompile TXT";
  await role("button", "Recompile as a new revision").click();
  await expect(page.locator(".study summary").first()).toContainText(
    "Revision 2",
    { timeout: 90000 },
  );
  stage = "Delete recompiled TXT";
  if (!(await role("button", "Delete document").isVisible()))
    await page.getByText("Manage document").click();
  await role("button", "Delete document").click();
  await role("button", "Confirm deletion").click();
  await expect(page.getByText(/library is empty/)).toBeVisible();
  await page.getByRole("link", { name: /Dashboard/ }).click();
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
  await page.goto(base + "/library");
  await expect(role("heading", "Welcome back")).toBeVisible();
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
  console.error(
    "Failed stage",
    stage,
    error.name,
    error.stack?.match(/journey.mjs:\d+:\d+/)?.[0],
  );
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
