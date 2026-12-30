import { test, expect } from "@playwright/test";
import fs from "node:fs";
for (const width of [1440, 768, 375])
  test("Atlas at " + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 940 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    for (const route of [
      "",
      "ranks",
      "india",
      "care",
      "quality",
      "methodology",
      "project",
    ]) {
      const r = await page.goto("/" + route);
      expect(r?.status()).toBe(200);
      const github = "https://github.com/Kartik-Gore/covid19-atlas";
      await expect(
        page.locator("footer").getByRole("link", { name: "View on GitHub" }),
      ).toHaveAttribute("href", github);
      if (route === "" || route === "project") {
        const source = page
          .getByRole("main")
          .getByRole("link", { name: "View on GitHub" });
        await expect(source).toBeVisible();
        await expect(source).toHaveAttribute("href", github);
      }
      if (!["methodology", "project"].includes(route))
        await expect(page.locator(".context")).toContainText(
          "51 complete weeks",
        );
      await page.evaluate(() => document.fonts.ready);
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
        route,
      ).toBeLessThanOrEqual(width);
      if (width === 1440 || route === "" || route === "ranks")
        await page.screenshot({
          path: "docs/" + (route || "overview") + "-" + width + ".png",
        });
      if (route === "" && width === 1440) {
        await page.getByText("Date range", { exact: true }).click();
        await page.locator("input[type=date]").first().fill("2021-12-30");
        await expect(page.locator(".empty")).toBeVisible();
        await page.locator("input[type=date]").first().fill("2020-12-28");
        await expect(page.locator(".context")).toContainText(
          "52 complete weeks",
        );
        await page.getByText("Date range", { exact: true }).click();
        await page.getByText("Reset", { exact: true }).click();
        await page.getByText("Show data table").click();
        await expect(page.locator("tbody tr")).toHaveCount(186);
      }
      if (route === "ranks") {
        await page.getByLabel("Search countries").fill("India");
        await expect(page.locator("tbody tr")).toHaveCount(1);
        await expect(page.locator("tbody")).toContainText("330,247");
        await expect(page.locator("tbody")).toContainText("109");
        const [file] = await Promise.all([
          page.waitForEvent("download"),
          page.getByText("Download CSV").click(),
        ]);
        expect(fs.readFileSync(await file.path(), "utf8")).toContain("330247");
        await page.getByText("Share", { exact: true }).click();
        await expect(page.getByText("Copied")).toBeVisible();
        expect(
          await page.evaluate(() => navigator.clipboard.readText()),
        ).toEqual(page.url());
        await page.reload();
        await expect(page.locator("tbody tr")).toHaveCount(1);
        await page.getByText("Reset", { exact: true }).click();
        await expect(page.locator("tbody tr")).toHaveCount(186);
        await page.getByLabel("Min. population").selectOption("1000000");
        await expect(page.locator("tbody tr")).toHaveCount(154);
        await page
          .getByLabel("Region", { exact: false })
          .first()
          .selectOption("Asia");
        await page.getByLabel("Indicator").selectOption("Cases");
        await expect(page.locator("thead")).toContainText("cases");
        await page.getByText("View exclusions", { exact: false }).click();
        await expect(page.locator(".excluded")).toBeVisible();
        await page.getByLabel("Period", { exact: true }).selectOption("2024");
        await expect(page.locator(".empty")).toBeVisible();
      }
      if (route === "india")
        await expect(page.locator("tbody")).toContainText("328,167");
      if (route === "project" && width === 1440)
        for (const url of await page
          .locator('a[href^="/"]')
          .evaluateAll((links) => links.map((a) => a.getAttribute("href")!)))
          expect((await page.request.get(url)).ok(), url).toBeTruthy();
    }
    expect(errors).toEqual([]);
  });
