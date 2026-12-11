import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локатор — prompts/ajil3.md
// demo-v2.html-ийн DOM-д #loginBtn алга болсон тул AI бүтцэд суурилсан CSS локатор санал болгосон.
// Энэ засвар ЗӨВХӨН v2-ын DOM-д зориулагдсан (v1-д .auth-form байхгүй тул унадаг —
// results/pw-healed-on-v1.txt), тиймээс хуудсыг v2 гэж тогтмол заав.
test('self-healing локатор (AI) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('form.auth-form button[type="submit"]').click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг (role) ба нэрээр олно
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
