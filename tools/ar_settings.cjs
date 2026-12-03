const path = require('path');
const fs = require('fs');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright-core');
const base = process.argv[2] || 'http://127.0.0.1:8773/';
const out = process.argv[3] || path.join(process.cwd(), 'temp', 'ar-final');
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const context = await browser.newContext({ viewport: { width: 900, height: 1600 }, isMobile: true, hasTouch: true });
  const page = await context.newPage();
  const text = () => page.evaluate(() => (document.body.innerText || '').slice(0, 1200));
  const realClick = async (label) => {
    const loc = page.locator('button, [role="button"], .menu-card').filter({ hasText: label });
    if (!(await loc.count())) return false;
    await loc.last().click({ timeout: 8000, force: true }).catch(() => {});
    await page.waitForTimeout(1200);
    return true;
  };
  await page.goto(base, { waitUntil: 'load', timeout: 120000 });
  await page.evaluate(() => localStorage.setItem('ygo-language', 'ar'));
  await page.reload({ waitUntil: 'load', timeout: 120000 });
  for (let i = 0; i < 120; i++) {
    const t = await text();
    if (t.includes('المقتنيات') && !/الخطوة \d|جارٍ تحميل|assets ·/.test(t)) break;
    await page.waitForTimeout(2000);
  }
  await page.waitForTimeout(1500);
  await realClick('ابدأ عاجلاً');
  for (let i = 0; i < 30; i++) {
    const t = await text();
    if (t.includes('المقتنيات') && !/الخطوة \d|جارٍ تحميل|assets ·/.test(t)) break;
    await page.waitForTimeout(1500);
  }
  for (let i = 0; i < 6; i++) {
    if (!(await text()).includes('حفظ السحابة')) break;
    await realClick('ليس الآن');
    await page.waitForTimeout(1000);
  }
  for (let i = 0; i < 4; i++) {
    const t = await text();
    if (!/ملاحظات التصحيح|ما الجديد في الإصدار/.test(t)) break;
    await realClick('إغلاق');
    await page.waitForTimeout(1500);
  }
  const card = page.locator('.menu-card').filter({ hasText: 'الإعدادات' }).first();
  await card.evaluate((el) => el.click());
  await page.waitForTimeout(900);
  await card.evaluate((el) => el.click());
  await page.waitForTimeout(2800);
  await page.screenshot({ path: path.join(out, '05-settings.png') });
  console.log('== 05-settings ==\n' + JSON.stringify(await text()));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
