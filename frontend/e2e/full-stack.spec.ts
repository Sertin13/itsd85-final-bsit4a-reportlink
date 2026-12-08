import { expect, test, type Page } from "@playwright/test";

const studentEmail = process.env.REPORTLINK_E2E_STUDENT_EMAIL ?? "";
const studentPassword = process.env.REPORTLINK_E2E_STUDENT_PASSWORD ?? "";
const otherStudentReportId = process.env.REPORTLINK_E2E_OTHER_REPORT_ID ?? "";
const adminEmail = process.env.REPORTLINK_E2E_ADMIN_EMAIL ?? "";
const adminPassword = process.env.REPORTLINK_E2E_ADMIN_PASSWORD ?? "";
const emptyStudentEmail = process.env.REPORTLINK_E2E_EMPTY_STUDENT_EMAIL ?? "";
const emptyStudentPassword = process.env.REPORTLINK_E2E_EMPTY_STUDENT_PASSWORD ?? "";
const locationId = process.env.REPORTLINK_E2E_LOCATION_ID ?? "";
const reportTitle = process.env.REPORTLINK_E2E_REPORT_TITLE ?? "Checkpoint 17 synthetic fan issue";
const updatedReportTitle = `${reportTitle} updated`;
const expectNlpMatch = process.env.REPORTLINK_E2E_EXPECT_NLP_MATCH === "true";
const fixtureSuffix = process.env.REPORTLINK_E2E_SUFFIX ?? "local";
const referencedBuilding = process.env.REPORTLINK_E2E_REFERENCED_BUILDING ?? `Checkpoint 19 Synthetic Building ${fixtureSuffix}`;
const annexBuilding = process.env.REPORTLINK_E2E_ANNEX_BUILDING ?? `Checkpoint 19 Synthetic Annex ${fixtureSuffix}`;

test.skip(
  !studentEmail || !studentPassword || !otherStudentReportId || !adminEmail || !adminPassword ||
    !emptyStudentEmail || !emptyStudentPassword || !locationId,
  "Requires the Checkpoint 17 synthetic accounts and isolated API/test database.",
);

async function signIn(page: Page, email: string, password: string) {
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password").fill(password);
  const loginResponse = page.waitForResponse((response) =>
    response.url().endsWith("/api/v1/auth/login") && response.status() === 200,
  );
  await page.getByRole("button", { name: "Sign in" }).click();
  return (await (await loginResponse).json()).access_token as string;
}

function sameOriginApiUrl(page: Page, path: string) {
  return new URL(path, page.url()).toString();
}

test("real API flows preserve roles, report ownership, status history and NLP fallback", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await signIn(page, studentEmail, studentPassword);
  await expect(page.getByRole("heading", { name: "Your dashboard" })).toBeVisible();
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
  }
  await page.setViewportSize({ width: 390, height: 844 });

  await page.getByRole("link", { name: "New report" }).click();
  await expect(page.getByLabel("Location")).toBeEnabled();
  await page.getByLabel("Report title").fill("bad");
  await page.getByLabel("Location").selectOption(locationId);
  await page.getByLabel("Description").fill("short");
  await page.getByRole("button", { name: "Check for similar reports" }).click();
  await expect(page.getByText("Use 5 to 150 characters.")).toBeVisible();
  await expect(page.getByText("Use 10 to 2,000 characters.")).toBeVisible();
  await page.getByLabel("Report title").fill(reportTitle);
  await page.getByLabel("Location").selectOption(locationId);
  await page.getByLabel("Description").fill("Synthetic integration test report for a classroom fan.");
  await page.getByRole("button", { name: "Check for similar reports" }).click();
  if (expectNlpMatch) {
    await expect(page.getByText("Possible matches · review these sanitized suggestions.")).toBeVisible();
    await expect(page.getByRole("heading", { name: "Potentially similar report" })).toBeVisible();
  } else {
    await expect(page.getByRole("status")).toContainText("You may continue submitting your report");
  }
  await page.getByRole("button", { name: "Submit report" }).click();
  await expect(page.getByText("Your report was submitted.")).toBeVisible();
  const reportUrl = page.url();
  const reportId = reportUrl.match(/\/reports\/(\d+)$/)?.[1];
  expect(reportId).toBeTruthy();

  await page.getByRole("link", { name: "Edit report" }).click();
  await page.getByLabel("Report title").fill(updatedReportTitle);
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByRole("heading", { name: updatedReportTitle })).toBeVisible();

  await page.getByRole("button", { name: "Sign out" }).click();
  const studentToken = await signIn(page, studentEmail, studentPassword);
  const otherReportResponse = await page.request.get(sameOriginApiUrl(page, `/api/v1/reports/${otherStudentReportId}`), {
    headers: { Authorization: `Bearer ${studentToken}` },
  });
  expect(otherReportResponse.status()).toBe(404);
  const otherReportBody = await otherReportResponse.text();
  expect(otherReportBody).not.toContain("Synthetic private description");
  const otherHistoryResponse = await page.request.get(sameOriginApiUrl(page, `/api/v1/reports/${otherStudentReportId}/history`), {
    headers: { Authorization: `Bearer ${studentToken}` },
  });
  expect(otherHistoryResponse.status()).toBe(404);
  const studentDetectionLogsResponse = await page.request.get(sameOriginApiUrl(page, "/api/v1/detection-logs"), {
    headers: { Authorization: `Bearer ${studentToken}` },
  });
  expect(studentDetectionLogsResponse.status()).toBe(403);

  await page.getByRole("button", { name: "Sign out" }).click();
  await signIn(page, adminEmail, adminPassword);
  await page.getByRole("link", { name: "Report queue" }).first().click();
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator("article").filter({ hasText: updatedReportTitle }).getByRole("link", { name: "View" }).click();
  await page.getByRole("button", { name: "Mark in progress" }).click();
  await expect(page.getByText("In progress").first()).toBeVisible();
  await expect(page.getByText("Status history")).toBeVisible();

  await page.getByRole("link", { name: "Locations" }).first().click();
  await page.getByRole("link", { name: "Add location" }).click();
  await page.getByLabel("Building").fill(annexBuilding);
  await page.getByLabel("Room").fill("Integration Room");
  await page.getByRole("button", { name: "Add location" }).click();
  await expect(page.getByText(annexBuilding)).toBeVisible();
  await page.locator("article").filter({ hasText: annexBuilding }).getByRole("link", { name: "Edit" }).click();
  await page.getByLabel("Room").fill("Updated Integration Room");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Updated Integration Room")).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("article").filter({ hasText: annexBuilding }).getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText("Location deleted.")).toBeVisible();

  await page.getByLabel("Search building or room").fill(referencedBuilding);
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.locator("article").filter({ hasText: referencedBuilding })).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page.locator("article").filter({ hasText: referencedBuilding }).getByRole("button", { name: "Delete" }).click();
  await expect(page.getByText("This location is referenced by a report and cannot be deleted.")).toBeVisible();

  await page.getByRole("link", { name: "Detection logs" }).first().click();
  await expect(page.getByRole("heading", { name: "Detection logs" })).toBeVisible();
  await expect(page.getByText("Checkpoint 17 synthetic reference").first()).toBeVisible();
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(page.locator("html").evaluate((element) => element.scrollWidth <= window.innerWidth)).resolves.toBe(true);
  }

  await page.getByRole("button", { name: "Sign out" }).click();
  await signIn(page, emptyStudentEmail, emptyStudentPassword);
  await expect(page.getByText("You have not submitted a report yet.")).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).click();
  await signIn(page, studentEmail, studentPassword);
  await page.getByRole("link", { name: updatedReportTitle }).click();
  await expect(page.getByText("In progress").first()).toBeVisible();
  await expect(page.getByText("Status history")).toBeVisible();
  await expect(page.getByRole("navigation").getByRole("link", { name: "Detection logs" })).toHaveCount(0);

  await page.route("**/api/v1/reports?**", async (route) => {
    const headers = { ...route.request().headers(), authorization: "Bearer deliberately-invalid-synthetic-token" };
    await route.continue({ headers });
  });
  await page.getByRole("link", { name: "Dashboard" }).click();
  await expect(page).toHaveURL(/\/login$/);
  await expect(page.getByRole("status")).toContainText("Your session expired. Sign in again.");
});
