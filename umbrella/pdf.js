// HTML → PDF بـ Playwright (الأداة الأساسية للـ PDF والبديل 1 للعروض). الاستخدام: node pdf.js in.html out.pdf [landscape]
const {chromium} = require('playwright');
(async () => {
  const [inp, out, land] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + require('path').resolve(inp), {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({path: out, format: 'A4', landscape: land === 'landscape', printBackground: true, preferCSSPageSize: true});
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
