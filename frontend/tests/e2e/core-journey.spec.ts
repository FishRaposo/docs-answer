import { expect, test } from "@playwright/test";

// Runs against the static demo export (mock adapter, cached answers). The
// local run exercises the same screens against the FastAPI backend.
test("demo journey: ask -> cited answer -> why panel -> refusal", async ({ page }) => {
  const errors: string[] = [];
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  // Zero off-origin requests: every request must stay on the demo host.
  page.on("request", (r) => {
    const url = new URL(r.url());
    expect(url.host).toBe("127.0.0.1:3113");
  });

  await page.goto("");
  await expect(page.getByRole("heading", { name: /Ask the FastAPI docs/ })).toBeVisible();
  await expect(page.getByText("Sample data")).toBeVisible();

  // A cached, answerable question -> cited answer.
  await page.getByRole("button", { name: "How do I enable CORS so a browser frontend can call the API?" }).click();
  await expect(page.getByText("answered")).toBeVisible();
  await expect(page.getByText(/Cross-Origin Resource Sharing/).first()).toBeVisible();
  await expect(page.getByText(/\[1\]/).first()).toBeVisible();

  // The why panel shows retrieved passages and the citation check.
  await page.getByRole("button", { name: /Why this answer/ }).click();
  await expect(page.getByText("Citation check")).toBeVisible();
  await expect(page.getByText(/resolve to retrieved chunks/)).toBeVisible();
  await expect(page.getByText(/cors\.md/).first()).toBeVisible();

  // A nonsense question -> honest refusal, not a guess.
  await page.getByRole("button", { name: "How do I bake bread?" }).click();
  await expect(page.getByText("refused")).toBeVisible();
  await expect(page.getByText(/refuse rather than guess/)).toBeVisible();

  expect(errors).toEqual([]);
});
