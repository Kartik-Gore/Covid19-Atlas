import { test, expect } from "@playwright/test";

test("Ranking details follow the indicator, date range and comparison cohort", async ({
  page,
}) => {
  await page.goto("/ranks");
  const tip = page.getByRole("tooltip");
  const india = page.locator('.slope [data-rank="IND"]');
  await expect(page.locator(".interpretation")).toContainText(
    "healthcare performance",
  );
  await india.scrollIntoViewIfNeeded();
  await india.locator("text").first().hover();
  await expect(tip).toContainText("India · #3 → #109");
  await expect(tip).toContainText("4 Jan 2021 – 26 Dec 2021");
  await expect(tip).toContainText("330,247 deaths ÷ 1,425,423,209 × 1,000,000");
  await expect(tip).toContainText("231.7 per million");
  await expect(tip).toContainText("/51 weeks");
  await page.keyboard.press("Escape");
  await expect(tip).toBeHidden();
  await india.focus();
  await expect(tip).toContainText("2022 population (OWID)");
  await page.getByLabel("Indicator").selectOption("Cases");
  await page.getByLabel("Period", { exact: true }).selectOption("2020");
  await expect(page.locator(".context")).toContainText("2020");
  const country = page.locator("tbody button").first();
  await country.click();
  await expect(tip).toContainText("cases ÷");
  await expect(tip).toContainText("27 Dec 2020");
  await page.goto("/india");
  await page.locator('tbody [data-rank="IND"]').click();
  await expect(tip).toContainText("50 shared weeks");
  await expect(tip).toContainText("328,167 deaths");
  await page.goto("/");
  await page.locator('.map [data-rank="IND"]').hover();
  await expect(tip).toContainText("India");
  await page.goto("/methodology");
  await expect(page.locator(".interpretation")).toContainText("Age structure");
});

test.describe("Mobile ranking details", () => {
  test.use({ hasTouch: true, viewport: { width: 375, height: 760 } });
  test("tap to inspect and dismiss", async ({ page }) => {
    await page.goto("/ranks");
    await page.locator('.paired [data-rank="IND"]').tap();
    const tip = page.getByRole("tooltip");
    await expect(tip).toContainText("1,425,423,209");
    await expect(tip).toBeInViewport({ ratio: 1 });
    await page.touchscreen.tap(2, 100);
    await expect(tip).toBeHidden();
  });
});
