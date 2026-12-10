import { expect, test, type Page } from "@playwright/test";

const admin = { id: 1, name: "Synthetic Admin", email: "admin@example.test", role: "admin" };
const student = { id: 5, name: "Synthetic Student", email: "student@example.test", role: "student" };
const report = {
  id: 12, user_id: 5, location_id: 2, category: "appliance", title: "Broken classroom fan",
  description: "The ceiling fan has stopped working.", status: "pending",
  created_at: "2026-12-01T12:00:00Z", updated_at: "2026-12-01T12:00:00Z",
};
const location = { id: 2, building: "Synthetic Building", room: "Room 101", created_at: "2026-12-01T12:00:00Z", updated_at: "2026-12-01T12:00:00Z" };
const pageResult = (items: unknown[], total = items.length) => ({ items, page: 1, page_size: 10, total, total_pages: total ? 1 : 0 });
const fulfill = (route: Parameters<Parameters<Page["route"]>[1]>[0], body: unknown, status = 200) =>
  route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });

async function mockAdminApis(page: Page) {
  let currentReport = { ...report };
  let history = [{ id: 1, report_id: 12, previous_status: null, status: "pending", timestamp: report.created_at }];
  let locations = [{ ...location }];
  let logRequest = "";

  await page.route("**/api/v1/auth/login", async (route) => {
    const email = route.request().postDataJSON().email;
    await fulfill(route, { access_token: "synthetic-token", token_type: "bearer", expires_in: 3600, user: email === student.email ? student : admin });
  });
  await page.route("**/api/v1/reports?**", async (route) => fulfill(route, pageResult([currentReport], 1)));
  await page.route("**/api/v1/reports/groups?**", async (route) => fulfill(route, {
    items: [{ location_id: 2, building: location.building, room: location.room, report_count: 1, categories: [{ category: "appliance", report_count: 1 }] }],
    page: 1, page_size: 10, total: 1, total_reports: 1, total_pages: 1,
  }));
  await page.route("**/api/v1/reports/groups/2/categories/appliance?**", async (route) => fulfill(route, {
    items: [{ id: currentReport.id, user_id: currentReport.user_id, reporter_name: student.name, location_id: 2, category: "appliance", title: currentReport.title, status: currentReport.status, created_at: currentReport.created_at, updated_at: currentReport.updated_at }],
    page: 1, page_size: 10, total: 1, total_pages: 1,
  }));
  await page.route("**/api/v1/reports/12/status", async (route) => {
    const body = route.request().postDataJSON();
    history = [...history, { id: 2, report_id: 12, previous_status: currentReport.status, status: body.status, timestamp: report.updated_at }];
    currentReport = { ...currentReport, status: body.status };
    await fulfill(route, currentReport);
  });
  await page.route("**/api/v1/reports/12/history", async (route) => fulfill(route, { items: history }));
  await page.route("**/api/v1/reports/12", async (route) => {
    if (route.request().method() === "PATCH") {
      currentReport = { ...currentReport, ...route.request().postDataJSON() };
      await fulfill(route, currentReport);
    } else await fulfill(route, currentReport);
  });
  await page.route("**/api/v1/locations?**", async (route) => fulfill(route, pageResult(locations)));
  await page.route("**/api/v1/locations/2", async (route) => {
    if (route.request().method() === "DELETE") await fulfill(route, { error: { message: "Location is referenced by a report." } }, 409);
    else if (route.request().method() === "PATCH") {
      const updated = { ...locations[0], ...route.request().postDataJSON() };
      locations[0] = updated;
      await fulfill(route, updated);
    } else await fulfill(route, locations[0]);
  });
  await page.route("**/api/v1/locations/3", async (route) => {
    if (route.request().method() === "DELETE") {
      locations = locations.filter((item) => item.id !== 3);
      await route.fulfill({ status: 204 });
    } else if (route.request().method() === "PATCH") {
      const item = locations.find((entry) => entry.id === 3)!;
      const updated = { ...item, ...route.request().postDataJSON() };
      locations = locations.map((entry) => entry.id === 3 ? updated : entry);
      await fulfill(route, updated);
    } else await fulfill(route, locations.find((item) => item.id === 3));
  });
  await page.route("**/api/v1/locations", async (route) => {
    if (route.request().method() === "POST") {
      const body = route.request().postDataJSON();
      if (body.room === "Room 101") await fulfill(route, { error: { message: "Location already exists." } }, 409);
      else {
        const created = { ...location, id: 3, building: body.building, room: body.room };
        locations = [...locations, created];
        await fulfill(route, created, 201);
      }
    } else await fulfill(route, pageResult(locations));
  });
  await page.route("**/api/v1/detection-logs?**", async (route) => {
    logRequest = route.request().url();
    await fulfill(route, { items: [{
      id: 7, user_id: 5, report_id: null, input_reference: "synthetic-reference",
      output: [{ report_id: 99, similarity: 0.82, private_description: "must not render" }],
      score: 0.82, version: "tfidf-v1", threshold: 0.7, outcome: "success",
      processing_ms: 12.4, timestamp: "2026-12-02T12:00:00Z",
    }], page: 1, page_size: 20, total: 1 });
  });
  return { getLogRequest: () => logRequest };
}

async function signIn(page: Page, email = admin.email) {
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password").fill("synthetic-password");
  await page.getByRole("button", { name: "Sign in" }).click();
}

test("admin manages reports and valid status transitions on a narrow viewport", async ({ page }) => {
  await mockAdminApis(page);
  await page.setViewportSize({ width: 360, height: 800 });
  await signIn(page);
  await expect(page.getByRole("heading", { name: "Administrator dashboard" })).toBeVisible();
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);

  await page.getByRole("navigation", { name: "Mobile navigation" }).getByRole("link", { name: "Report queue" }).click();
  await expect(page.getByRole("heading", { name: "Reports by location and concern" })).toBeVisible();
  await page.locator("summary").filter({ hasText: "Synthetic Building" }).click();
  await page.locator("summary").filter({ hasText: "Appliance" }).last().click();
  await page.getByRole("link", { name: report.title }).click();
  await expect(page.getByRole("heading", { name: report.title })).toBeVisible();
  await expect(page.getByRole("button", { name: "Mark in progress" })).toBeVisible();
  await page.getByRole("button", { name: "Mark in progress" }).click();
  await expect(page.getByText("Report status and history were updated.")).toBeVisible();
  await expect(page.getByText("In progress").first()).toBeVisible();
  await page.getByRole("link", { name: "Edit report" }).click();
  await page.getByLabel("Report title").fill("Updated synthetic report");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByRole("heading", { name: "Updated synthetic report" })).toBeVisible();
  await expect(page.getByText("In progress").first()).toBeVisible();
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
});

test("admin sees an invalid-transition response without changing the displayed status", async ({ page }) => {
  await mockAdminApis(page);
  await page.route("**/api/v1/reports/12/status", async (route) => fulfill(route, {
    error: { code: "INVALID_TRANSITION", message: "Invalid report status transition.", details: [] },
  }, 422));
  await signIn(page);
  await page.getByRole("link", { name: "Report queue" }).first().click();
  await page.locator("summary").filter({ hasText: "Synthetic Building" }).click();
  await page.locator("summary").filter({ hasText: "Appliance" }).last().click();
  await page.getByRole("link", { name: report.title }).click();
  await page.getByRole("button", { name: "Mark in progress" }).click();
  await expect(page.getByRole("alert")).toContainText("current report rules");
  await expect(page.getByText("Pending").first()).toBeVisible();
});

test("location conflicts explain duplicate and referenced-location responses", async ({ page }) => {
  await mockAdminApis(page);
  await page.setViewportSize({ width: 360, height: 800 });
  await signIn(page);
  await page.getByRole("link", { name: "Locations" }).first().click();
  await expect(page.getByRole("heading", { name: "Campus locations" })).toBeVisible();
  await page.getByRole("link", { name: "Add location" }).click();
  await page.getByLabel("Building").focus();
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Room")).toBeFocused();
  await page.getByLabel("Building").fill("Synthetic Building");
  await page.getByLabel("Room").fill("Room 101");
  await page.getByRole("button", { name: "Add location" }).click();
  await expect(page.getByText("A location with this building and room already exists.")).toBeVisible();

  await page.getByRole("link", { name: "Campus locations" }).click();
  await page.getByRole("link", { name: "Add location" }).click();
  await page.getByLabel("Building").fill("Synthetic Annex");
  await page.getByLabel("Room").fill("Room 8");
  await page.getByRole("button", { name: "Add location" }).click();
  await expect(page.getByRole("heading", { name: "Campus locations" })).toBeVisible();
  await expect(page.getByText("Synthetic Annex")).toBeVisible();
  await page.locator('a[href="/admin/locations/3/edit"]').click();
  await page.getByLabel("Room").fill("Room 9");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Room 9")).toBeVisible();

  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("article").filter({ hasText: "Synthetic Building" }).getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText("This location is referenced by a report and cannot be deleted.")).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("article").filter({ hasText: "Synthetic Annex" }).getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText("Location deleted.")).toBeVisible();
  await expect(page.getByText("Synthetic Annex")).toHaveCount(0);
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
});

test("detection-log view stays minimized and rejects student access to admin routes", async ({ page }) => {
  const { getLogRequest } = await mockAdminApis(page);
  await page.setViewportSize({ width: 360, height: 800 });
  await signIn(page);
  await page.getByRole("link", { name: "Detection logs" }).first().click();
  await expect(page.getByRole("heading", { name: "Detection logs" })).toBeVisible();
  await expect(page.getByText(/NLP health is not exposed by the API/i)).toBeVisible();
  await expect(page.getByText("Report #99 (82%)")).toBeVisible();
  await expect(page.getByText("must not render")).toHaveCount(0);
  await page.getByLabel("Outcome").fill("success");
  await page.getByRole("button", { name: "Apply filters" }).click();
  await expect.poll(getLogRequest).toContain("outcome=success");
  await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);

  await page.getByRole("button", { name: "Sign out" }).click();
  await signIn(page, student.email);
  await expect(page.getByRole("heading", { name: "Your dashboard" })).toBeVisible();
  await page.evaluate(() => {
    window.history.pushState({}, "", "/admin/detection-logs");
    window.dispatchEvent(new PopStateEvent("popstate"));
  });
  await expect(page.getByRole("heading", { name: "Your dashboard" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Mobile navigation" }).getByRole("link", { name: "Detection logs" })).toHaveCount(0);
});
