import { expect, test } from "@playwright/test";
import { expectNoA11yViolations } from "../helpers/axe";

for (const [name, path, waitFor] of [
  ["ask", "", "Ask the FastAPI docs"],
  ["evals", "evals/", "published cases"],
  ["corpus", "corpus/", "MIT licence"],
] as const) {
  test(`axe: ${name}`, async ({ page }) => {
    await page.goto(path);
    await expect(page.getByText(waitFor).first()).toBeVisible();
    await expectNoA11yViolations(page);
  });
}
