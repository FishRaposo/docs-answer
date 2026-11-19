// Shared URLs must boot directly under the Pages base path.
import { expect, test } from "@playwright/test";

test("evals deep link boots", async ({ page }) => {
  const response = await page.goto("evals/");
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Evaluation" })).toBeVisible();
  await expect(page.getByText(/published cases/)).toBeVisible();
  await expect(page.getByText(/deterministic mock/)).toBeVisible();
});

test("corpus deep link boots", async ({ page }) => {
  const response = await page.goto("corpus/");
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Corpus" })).toBeVisible();
  await expect(page.getByText(/MIT licence/)).toBeVisible();
});
