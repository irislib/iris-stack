import { expect, test } from '@playwright/test';

test('the overview is readable without JavaScript and links to documented capabilities', async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  const response = await page.goto('http://127.0.0.1:4178/decentralize/');
  expect(response?.status()).toBe(200);
  await expect(page).toHaveTitle('Decentralize everything — Iris');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Decentralize everything.');
  await expect(page.getByRole('columnheader')).toHaveText(['Use', 'Alternative to', 'Built with', 'Try it']);
  await expect(page.getByRole('row').filter({ hasText: 'WhatsApp, Signal & Telegram' }).getByRole('link', { name: 'Iris Chat' })).toBeVisible();
  await expect(page.getByText('hashtree-nostr · hashtree-index')).toBeVisible();
  for (const destination of ['https://irischat.org/', 'https://market.iris.to/', 'https://nostrvpn.org/', 'https://hashtree.cc/', 'https://irisdrive.org/', 'https://apps.iris.to/', 'https://git.iris.to/about.html']) {
    await expect(page.locator(`a[href="${destination}"]`).first()).toBeVisible();
  }
  for (const link of await page.locator('.protocol, .package-names a').all()) {
    await expect(link).toHaveAttribute('href', /^https:\/\/(github\.com\/|git\.iris\.to\/#\/)/);
  }
  await expect(page.locator('.markets').getByRole('link', { name: 'hashtree-index', exact: true })).toHaveAttribute('href', /hashtree\/rust\/crates\/hashtree-index$/);
  const apps = await page.locator('.app a').evaluateAll(links => links.map(link => link.getAttribute('href')));
  const productIndex = await (await page.request.get('/llms.txt')).text();
  for (const url of new Set(apps)) {
    expect(productIndex, `missing overview app ${url}`).toContain(`](${url})`);
  }
  await context.close();

  const guide = await browser.newPage();
  await guide.goto('http://127.0.0.1:4178/');
  await guide.getByRole('link', { name: 'Decentralize everything', exact: true }).click();
  await expect(guide).toHaveTitle('Decentralize everything — Iris');
  await guide.close();
});

test('keeps the overview legible across desktop and phone layouts', async ({ page }) => {
  for (const width of [1280, 768, 390, 320]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('/decentralize/');
    await page.evaluate(() => document.fonts.ready);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow, `horizontal overflow at ${width}px`).toBeLessThanOrEqual(1);
    for (const link of await page.locator('.protocol').all()) await expect(link).toBeVisible();
    if (width === 390) await page.screenshot({ path: 'test-results/decentralize-mobile.png', fullPage: true });
  }
  await page.emulateMedia({ colorScheme: 'dark' });
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.screenshot({ path: 'test-results/decentralize-dark.png', fullPage: true });
});
