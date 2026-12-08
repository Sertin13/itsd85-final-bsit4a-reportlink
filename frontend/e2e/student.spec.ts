import { expect, test } from "@playwright/test";

const student = {
  id: 9,
  name: "Synthetic Student",
  email: "student@example.test",
  role: "student",
};

test("login and dashboard fit a 360px viewport and support keyboard navigation", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/login");
  await page.keyboard.press("Tab");
  await expect(page.locator("#email")).toBeFocused();
  await expect.poll(() => page.locator("#email").evaluate((element) => getComputedStyle(element).outlineStyle)).toBe("solid");
  await page.keyboard.press("Tab");
  await expect(page.locator("#password")).toBeFocused();
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);

  await page.route("**/api/v1/auth/login", async (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({ access_token: "synthetic-token", token_type: "bearer", expires_in: 3600, user: student }),
  }));
  await page.route("**/api/v1/reports?**", async (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({ items: [], page: 1, page_size: 5, total: 0, total_pages: 0 }),
  }));
  await page.getByLabel("Email address").fill(student.email);
  await page.getByLabel("Password").fill("synthetic-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Your dashboard" })).toBeVisible();
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
  await expect(page.getByRole("link", { name: "New report" })).toBeVisible();
  await page.route("**/api/v1/locations?**", async (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({
      items: [{ id: 2, building: "Synthetic Building", room: "Room 101" }],
      page: 1, page_size: 100, total: 1, total_pages: 1,
    }),
  }));
  await page.getByRole("link", { name: "New report" }).click();
  await expect(page.getByRole("heading", { name: "Create report" })).toBeVisible();
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
  await page.setViewportSize({ width: 1440, height: 900 });
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
});
