// Capture the six evidence screens from the rebuilt APK's own web bundle.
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
  const text = () => page.evaluate(() => (document.body.innerText || '').slice(0, 1800));
  const shot = async (name) => {
    await page.waitForTimeout(1200);
    await page.screenshot({ path: path.join(out, `${name}.png`) });
    console.log(`== ${name} ==\n${JSON.stringify(await text())}\n`);
  };
  const realClick = async (label) => {
    const loc = page.locator('button, [role="button"], .menu-card, .cardbtn').filter({ hasText: label });
    if (!(await loc.count())) return false;
    await loc.last().click({ timeout: 8000, force: true }).catch(() => {});
    await page.waitForTimeout(1200);
    return true;
  };
  const boot = async () => {
    await page.goto(base, { waitUntil: 'load', timeout: 120000 });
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
  };
  const openMenu = async (label) => {
    const card = page.locator('.menu-card').filter({ hasText: label }).first();
    if (!(await card.count())) return false;
    await card.evaluate((el) => el.click());
    await page.waitForTimeout(900);
    await card.evaluate((el) => el.click());
    await page.waitForTimeout(2800);
    return true;
  };

  await page.goto(base, { waitUntil: 'load', timeout: 120000 });
  await page.evaluate(() => localStorage.setItem('ygo-language', 'ar'));
  await boot();

  // The 0.2.53 sheet opens by itself on the first menu; if not, open the bell.
  if (/إصلاح عاجل|ملاحظات التصحيح/.test(await text())) {
    await shot('02-patch-notes');
    await realClick('إغلاق');
    await page.waitForTimeout(1200);
  } else {
    const bell = page.locator('.patch-notes-button').first();
    if (await bell.count()) {
      await bell.click({ force: true }).catch(() => {});
      await page.waitForTimeout(2200);
      await shot('02-patch-notes');
      await realClick('إغلاق');
      await page.waitForTimeout(1200);
    }
  }
  await shot('01-menu');

  console.log('collection:', await openMenu('المقتنيات'));
  await shot('03-collection');
  const tile = page.locator('.cardgrid button, .cardgrid [data-id], .cardbtn').first();
  console.log('tiles:', await tile.count());
  if (await tile.count()) {
    await tile.click({ force: true }).catch(() => {});
    await page.waitForTimeout(2500);
    await shot('04-card-details');
  }

  await boot();
  console.log('settings:', await openMenu('الإعدادات'));
  await shot('05-settings');

  await boot();
  console.log('new run:', await openMenu('تشغيل جديد'));
  await realClick('نعم، ابدأ رحلتي');
  await page.waitForTimeout(3000);
  await shot('06-new-run');

  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
