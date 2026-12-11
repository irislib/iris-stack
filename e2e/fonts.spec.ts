import { expect, test } from '@playwright/test';

for (const path of ['/', '/decentralize/']) {
  test(`${path} keeps painted text stable when the local font arrives late`, async ({ page }) => {
    const fontRequests: string[] = [];
    let releaseFont!: () => void;
    const holdFont = new Promise<void>((resolve) => { releaseFont = resolve; });
    await page.route('**/*.woff2', async (route) => {
      fontRequests.push(route.request().url());
      await holdFont;
      await route.continue();
    });

    const heading = page.locator('h1');
    const textBounds = () => heading.evaluate((element) => {
      const range = document.createRange();
      range.selectNodeContents(element);
      return [...range.getClientRects()].map((rect) => rect.toJSON());
    });

    await page.goto(path, { waitUntil: 'domcontentloaded' });
    try {
      await heading.waitFor();
      await page.waitForFunction(() => performance.getEntriesByName('first-contentful-paint').length > 0);
      const before = await textBounds();
      const fontUrl = await page.locator('link[rel="preload"][as="font"]').evaluate((link: HTMLLinkElement) => link.href);
      expect(new URL(fontUrl).origin).toBe(new URL(page.url()).origin);
      expect(fontRequests).toEqual([fontUrl]);

      releaseFont();
      await page.evaluate(() => document.fonts.ready);
      expect(await textBounds()).toEqual(before);
      expect(fontRequests).toEqual([fontUrl]);
    } finally {
      releaseFont();
    }
  });
}
