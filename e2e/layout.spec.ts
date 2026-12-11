import { expect, test } from '@playwright/test';

test('phone readers can see the introduction and reach the index without scripts', async ({ browser }) => {
  const page = await browser.newPage({
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
    reducedMotion: 'reduce',
  });
  try {
    await page.goto('/');
    await expect(page.getByRole('heading', { level: 1 })).toBeInViewport();
    const shortcuts = page.getByRole('navigation', { name: 'Explore the stack' }).getByRole('link');
    await expect(shortcuts).toHaveCount(6);
    for (const link of await shortcuts.all()) {
      const href = await link.getAttribute('href');
      await expect(page.locator(`article ${href}`)).toHaveCount(1);
    }
    await page.getByRole('link', { name: 'Contents', exact: true }).click();
    await expect(page.locator('#table-of-contents')).toBeInViewport();
    await page.locator('#table-of-contents a[href="#identity"]').click();
    await expect(page.getByRole('heading', { name: '2. Identity', exact: true })).toBeInViewport();
  } finally {
    await page.close();
  }
});

test('tables stay within the reading column at tablet and phone widths', async ({ page }) => {
  await page.goto('/');
  await page.evaluate(() => document.fonts.ready);
  for (const width of [320, 390, 720, 801, 820, 960, 1024, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    const dimensions = await page.locator('article').evaluate((article) => ({
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      excess: Math.max(...[...article.querySelectorAll('table')].map((table) => table.scrollWidth - article.clientWidth)),
    }));
    expect(dimensions.overflow, `page at ${width}px`).toBeLessThanOrEqual(1);
    expect(dimensions.excess, `tables at ${width}px`).toBeLessThanOrEqual(1);
  }
});

test('readers can jump between sections from a phone without losing their place', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 667 });
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/');
  await page.locator('article').getByRole('link', { name: 'Private messaging', exact: true }).click();
  await expect(page).toHaveURL(/#private-conversations$/);
  const contents = page.getByRole('button', { name: 'Contents' });
  await expect(contents).toBeInViewport();
  const top = await page.evaluate(() => window.scrollY);
  await contents.click();
  await expect(page.locator('nav [aria-current]')).toBeInViewport();
  await page.keyboard.press('Escape');
  await expect(contents).toHaveAttribute('aria-expanded', 'false');
  expect(await page.evaluate(() => window.scrollY)).toBe(top);
  await contents.click();
  await page.locator('nav a[href="#products"]').click();
  await expect(contents).toHaveAttribute('aria-expanded', 'false');
  await expect(page.locator('nav a[href="#products"]')).toHaveAttribute('aria-current', 'location');
  const heading = page.getByRole('heading', { name: '9. Products', exact: true });
  await expect(heading).toBeInViewport();
  const bottom = await contents.evaluate((button) => button.getBoundingClientRect().bottom);
  expect(await heading.evaluate((h) => h.getBoundingClientRect().top)).toBeGreaterThan(bottom);
});
