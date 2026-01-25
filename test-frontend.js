const { chromium } = require('playwright');

async function testFrontend() {
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();

  console.log('Loading http://localhost:5173...\n');

  try {
    await page.goto('http://localhost:5173', { waitUntil: 'networkidle', timeout: 15000 });
  } catch (e) {
    console.log('Warning: Network did not fully idle, continuing...');
  }

  await page.waitForTimeout(2000);

  // Screenshot 1: Table view with data
  await page.screenshot({ path: 'screenshot-full-data.png', fullPage: true });
  console.log('Screenshot: screenshot-full-data.png (Table view)');

  // Screenshot 2: Compare view with selections
  const checkboxes = page.locator('table button[role="checkbox"]');
  if (await checkboxes.count() >= 3) {
    await checkboxes.nth(0).click();
    await page.waitForTimeout(200);
    await checkboxes.nth(1).click();
    await page.waitForTimeout(200);
    await checkboxes.nth(2).click();
    await page.waitForTimeout(500);
  }

  await page.locator('button:has-text("Compare")').click();
  await page.waitForTimeout(1000);
  await page.screenshot({ path: 'screenshot-compare-full.png', fullPage: true });
  console.log('Screenshot: screenshot-compare-full.png (Compare view)');

  // Screenshot 3: Charts view
  await page.locator('button:has-text("Charts")').click();
  await page.waitForTimeout(1000);
  await page.screenshot({ path: 'screenshot-charts-full.png', fullPage: true });
  console.log('Screenshot: screenshot-charts-full.png (Charts view)');

  // Screenshot 4: Vehicle detail modal
  await page.locator('button:has-text("Table")').click();
  await page.waitForTimeout(500);
  const firstRow = page.locator('table tbody tr').first();
  await firstRow.locator('td').nth(3).click();
  await page.waitForTimeout(1000);
  await page.screenshot({ path: 'screenshot-detail-full.png', fullPage: true });
  console.log('Screenshot: screenshot-detail-full.png (Vehicle detail)');

  await browser.close();
  console.log('\nDone!');
}

testFrontend().catch(err => {
  console.error('Error:', err);
  process.exit(1);
});
