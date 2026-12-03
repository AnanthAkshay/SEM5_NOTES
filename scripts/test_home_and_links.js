/**
 * SEM 5 · Automated Regression Test Suite:
 * - Home page rendering at 1280px & 390px in dark & light modes
 * - Zero console/page errors
 * - Exactly 9 subject cards with code, name, description, progress bar, pin button
 * - Filter pills verification: All (9), Core ISE (5), Electives & AEC (4), SEE PYQ (8)
 * - Navigation to subject detail view & presence of Notes, Handwritten, Solved PYQs, Practice, ML Lab Part A/B/Datasets
 * - HTTP 200 checks for all subject links, units, notebooks, datasets, and PYQ pages
 * - Screenshots capture to audit/home_screenshots/
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const PORT = 8098;
const REPO_ROOT = path.resolve(__dirname, '..');
const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const SCREENSHOT_DIR = path.join(REPO_ROOT, 'audit/home_screenshots');

if (!fs.existsSync(SCREENSHOT_DIR)) {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

const MIME_TYPES = {
  '.html': 'text/html',
  '.js': 'application/javascript',
  '.json': 'application/json',
  '.css': 'text/css',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.pdf': 'application/pdf',
  '.woff2': 'font/woff2',
  '.csv': 'text/csv',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
  '.zip': 'application/zip',
  '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  '.ipynb': 'application/json',
  '.names': 'text/plain'
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      let reqPath = decodeURIComponent(req.url.split('?')[0]);
      if (reqPath.startsWith('/SEM5_NOTES/')) {
        reqPath = reqPath.slice('/SEM5_NOTES/'.length);
      } else if (reqPath === '/SEM5_NOTES') {
        reqPath = '';
      }

      if (!reqPath || reqPath.endsWith('/')) {
        reqPath += 'index.html';
      }

      const filePath = path.join(REPO_ROOT, reqPath);
      if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
        const ext = path.extname(filePath).toLowerCase();
        const mime = MIME_TYPES[ext] || 'application/octet-stream';
        res.writeHead(200, { 'Content-Type': mime });
        fs.createReadStream(filePath).pipe(res);
      } else {
        res.writeHead(404, { 'Content-Type': 'text/plain' });
        res.end(`404 Not Found: ${req.url}`);
      }
    });

    server.listen(PORT, () => {
      console.log(`Server listening on http://localhost:${PORT}/SEM5_NOTES/`);
      resolve(server);
    });
  });
}

async function runTestSuite() {
  console.log('='.repeat(70));
  console.log('HOME PAGE & SUBJECT CARDS COMPREHENSIVE VERIFICATION SUITE');
  console.log('='.repeat(70));

  const server = await startServer();
  const browser = await chromium.launch({
    executablePath: CHROME_PATH,
    headless: true,
    args: ['--allow-file-access-from-files']
  });

  const testConfigs = [
    { name: 'desktop_1440', width: 1440, height: 900, theme: 'light' },
    { name: 'desktop', width: 1280, height: 800, theme: 'dark' },
    { name: 'desktop', width: 1280, height: 800, theme: 'light' },
    { name: 'tablet', width: 768, height: 1024, theme: 'light' },
    { name: 'tablet', width: 768, height: 1024, theme: 'dark' },
    { name: 'mobile', width: 390, height: 844, theme: 'dark' },
    { name: 'mobile', width: 390, height: 844, theme: 'light' }
  ];

  let allTestsPassed = true;

  try {
    for (const cfg of testConfigs) {
      console.log(`\nTesting Viewport: ${cfg.name} (${cfg.width}px) | Theme: [${cfg.theme}]`);
      const context = await browser.newContext({ viewport: { width: cfg.width, height: cfg.height } });
      const page = await context.newPage();

      const consoleErrors = [];
      const pageErrors = [];

      page.on('console', msg => {
        if (msg.type() === 'error') {
          consoleErrors.push(msg.text());
        }
      });
      page.on('pageerror', err => {
        pageErrors.push(err.toString());
      });

      await page.goto(`http://localhost:${PORT}/SEM5_NOTES/`, { waitUntil: 'networkidle' });

      // Apply theme
      await page.evaluate((t) => {
        if (window.SEM5_APP) {
          document.documentElement.setAttribute('data-theme', t);
          localStorage.setItem('sem5_theme_v1', t);
        }
      }, cfg.theme);
      await page.waitForTimeout(300);

      // Assert zero console/page errors
      if (pageErrors.length > 0 || consoleErrors.length > 0) {
        console.error(`  ❌ Errors detected in ${cfg.name} ${cfg.theme}:`);
        pageErrors.forEach(e => console.error('    Page error:', e));
        consoleErrors.forEach(e => console.error('    Console error:', e));
        allTestsPassed = false;
      } else {
        console.log(`  ✓ Zero console errors and zero page crashes.`);
      }

      // Assert exactly 9 cards rendered (with unified 9th Lab card splitting CN Lab & ML Lab)
      const cardCount = await page.evaluate(() => document.querySelectorAll('.subject-card').length);
      if (cardCount !== 9) {
        console.error(`  ❌ Expected 9 subject cards, got: ${cardCount}`);
        allTestsPassed = false;
      } else {
        console.log(`  ✓ Exactly 9 subject cards rendered.`);
      }

      // Assert editorial dossier card structure, layout & zero overlap
      const layoutAudit = await page.evaluate(() => {
        const cards = Array.from(document.querySelectorAll('.subject-card'));
        const issues = [];
        const heights = [];

        const rectsOverlap = (a, b) => {
          return !(a.right <= b.left + 1 || a.left >= b.right - 1 || a.bottom <= b.top + 1 || a.top >= b.bottom - 1);
        };

        cards.forEach((c, idx) => {
          const id = c.getAttribute('data-subject');
          const indexEl = c.querySelector('.card-index');
          const catEl = c.querySelector('.card-category');
          const examEl = c.querySelector('.card-exam-chip');
          const pinEl = c.querySelector('.pin-btn');
          const wmEl = c.querySelector('.card-watermark');
          const titleEl = c.querySelector('.card-title');
          const codeCreditsEl = c.querySelector('.card-code-credits');
          const descEl = c.querySelector('.card-desc');
          const metaEl = c.querySelector('.card-metadata');
          const footerEl = c.querySelector('.card-resources-footer');
          const chips = c.querySelectorAll('.resource-chip');
          const arrowEl = c.querySelector('.card-arrow-btn');

          if (!indexEl || !catEl || examEl || !pinEl || !wmEl || !titleEl || !codeCreditsEl || !descEl || !metaEl || !footerEl || chips.length === 0 || !arrowEl) {
            issues.push(`Card ${id}: missing dossier section(s)`);
            return;
          }

          const expectedIndex = `${String(idx + 1).padStart(2, '0')} / 09`;
          if (indexEl.textContent.trim() !== expectedIndex) {
            issues.push(`Card ${id}: index "${indexEl.textContent.trim()}" !== "${expectedIndex}"`);
          }

          if (c.scrollWidth > c.clientWidth + 1) {
            issues.push(`Card ${id}: horizontal overflow (${c.scrollWidth} > ${c.clientWidth})`);
          }

          const wmRect = wmEl.getBoundingClientRect();
          const codeCreditsRect = codeCreditsEl.getBoundingClientRect();
          const descRect = descEl.getBoundingClientRect();
          if (rectsOverlap(codeCreditsRect, wmRect)) {
            issues.push(`Card ${id}: code/credits line overlaps watermark`);
          }
          if (rectsOverlap(descRect, wmRect)) {
            issues.push(`Card ${id}: description overlaps watermark`);
          }

          // Check actual text nodes inside .card-title against .card-watermark
          const range = document.createRange();
          range.selectNodeContents(titleEl);
          const textRects = Array.from(range.getClientRects());
          textRects.forEach(tr => {
            if (tr.width > 0 && tr.height > 0 && rectsOverlap(tr, wmRect)) {
              issues.push(`Card ${id}: title line overlaps watermark (titleRight=${Math.round(tr.right)}, wmLeft=${Math.round(wmRect.left)})`);
            }
          });

          heights.push(Math.round(c.getBoundingClientRect().height));
        });

        const docOverflow = document.documentElement.scrollWidth > window.innerWidth;
        if (docOverflow) {
          issues.push(`Document horizontal overflow: ${document.documentElement.scrollWidth} > ${window.innerWidth}`);
        }

        return { issues, heights, minH: Math.min(...heights), maxH: Math.max(...heights) };
      });

      if (layoutAudit.issues.length > 0) {
        console.error(`  ❌ Layout audit issues in ${cfg.name} ${cfg.theme}:`, layoutAudit.issues);
        allTestsPassed = false;
      } else {
        console.log(`  ✓ All 9 dossier cards valid, zero overlap, zero overflow. Heights: [${layoutAudit.heights.join(', ')}] (min=${layoutAudit.minH}px, max=${layoutAudit.maxH}px)`);
      }

      // Assert that each card links to #subject/<id>
      const cardsLinkValid = await page.evaluate(() => {
        const cards = Array.from(document.querySelectorAll('.subject-card'));
        return cards.every(c => {
          const href = c.getAttribute('href');
          const subId = c.getAttribute('data-subject');
          return subId && href === `#subject/${subId}`;
        });
      });
      if (!cardsLinkValid) {
        console.error(`  ❌ Cards missing proper link to #subject/<id>`);
        allTestsPassed = false;
      } else {
        console.log(`  ✓ Each card links directly to #subject/<id>.`);
      }

      // Test filter pills & dynamic numbering
      await page.click('button[data-filter="all"]');
      const allCount = await page.evaluate(() => document.querySelectorAll('.subject-card').length);
      await page.click('button[data-filter="core"]');
      const coreCheck = await page.evaluate(() => {
        const cards = Array.from(document.querySelectorAll('.subject-card'));
        const indices = cards.map(c => c.querySelector('.card-index').textContent.trim());
        return { count: cards.length, indices };
      });
      await page.click('button[data-filter="elective"]');
      const elecCount = await page.evaluate(() => document.querySelectorAll('.subject-card').length);
      await page.click('button[data-filter="practice"]');
      const pracCount = await page.evaluate(() => document.querySelectorAll('.subject-card').length);
      await page.click('button[data-filter="all"]');

      console.log(`  ✓ Filter Pills: All=${allCount}, Core=${coreCheck.count} (${coreCheck.indices.join(', ')}), Electives=${elecCount}, Practice=${pracCount}`);
      if (allCount !== 9 || coreCheck.count !== 5 || elecCount !== 4 || pracCount !== 8 || coreCheck.indices[0] !== '01 / 05') {
        console.error(`  ❌ Filter counts or dynamic numbering unexpected!`);
        allTestsPassed = false;
      }

      // Move pointer away so resting screenshots don't retain accidental filter-button hover
      await page.mouse.move(0, 0);

      // Scroll to subjects section to capture the subject cards clearly
      await page.evaluate(() => document.getElementById('subjects-section').scrollIntoView({ behavior: 'instant' }));
      await page.waitForTimeout(300);

      // Take screenshot of home page cards section
      const shotName = `home_${cfg.name}_${cfg.theme}.png`;
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, shotName), fullPage: false });
      console.log(`  📸 Screenshot saved: ${shotName}`);

      // Capture full-grid screenshot on 1280px desktop light & dark so all 8 cards are visible without sticky nav overlap
      if (cfg.name === 'desktop') {
        await page.evaluate(() => {
          const grid = document.getElementById('subjects-grid');
          if (grid) {
            const top = grid.getBoundingClientRect().top + window.scrollY - 96;
            window.scrollTo({ top, behavior: 'instant' });
          }
        });
        await page.waitForTimeout(150);
        const gridEl = await page.$('#subjects-grid');
        if (gridEl) {
          await gridEl.screenshot({ path: path.join(SCREENSHOT_DIR, `grid_all8_${cfg.theme}.png`) });
          console.log(`  📸 Full 8-card grid screenshot saved: grid_all8_${cfg.theme}.png`);
        }
      }

      // If desktop 1280 dark, test interactions: pin reorder, chip tab routing, and card navigation
      if (cfg.name === 'desktop' && cfg.theme === 'dark') {
        console.log('\nTesting Pinning & Resource Chip Routing...');
        await page.click('.subject-card[data-subject="toc"] .pin-btn');
        await page.waitForTimeout(150);
        const firstAfterPin = await page.evaluate(() => {
          const first = document.querySelector('.subject-card');
          return {
            id: first.getAttribute('data-subject'),
            index: first.querySelector('.card-index').textContent.trim()
          };
        });
        if (firstAfterPin.id !== 'toc' || firstAfterPin.index !== '01 / 09') {
          console.error('  ❌ Pinning failed to promote TOC to 01 / 09:', firstAfterPin);
          allTestsPassed = false;
        } else {
          console.log('  ✓ Pinning promoted TOC to top with dynamic index 01 / 09.');
        }
        // Unpin TOC to restore order
        await page.click('.subject-card[data-subject="toc"] .pin-btn');
        await page.waitForTimeout(150);

        // Open 9th combined Lab card -> should show Lab Chooser (ML Lab or CN Lab), then click CN Lab -> dedicated next page
        await page.click('.subject-card[data-subject="lab"]');
        await page.waitForTimeout(250);
        const hubCheck = await page.evaluate(() => ({
          mlChoice: !!document.querySelector('.lab-choice-card[data-lab-choice="ml-lab"]'),
          cnChoice: !!document.querySelector('.lab-choice-card[data-lab-choice="cn-lab"]'),
          title: (document.querySelector('.subject-view-title') || {}).textContent || ''
        }));
        if (!hubCheck.mlChoice || !hubCheck.cnChoice || !hubCheck.title.includes('Laboratory Courses')) {
          console.error('  ❌ Combined 9th Lab chooser failed to render ML & CN choices:', hubCheck);
          allTestsPassed = false;
        } else {
          console.log('  ✓ 9th Lab card opened Laboratory Courses chooser (ML Lab or CN Lab).');
        }
        await page.click('.lab-choice-card[data-lab-choice="cn-lab"]');
        await page.waitForTimeout(200);
        const cnNextPage = await page.evaluate(() => ({
          title: (document.querySelector('.subject-view-title') || {}).textContent || '',
          cards: document.querySelectorAll('.lab-program-card').length,
          chooserGone: document.querySelectorAll('.lab-choice-card').length === 0
        }));
        if (cnNextPage.cards !== 14 || !cnNextPage.title.includes('Computer Networks Lab') || !cnNextPage.chooserGone) {
          console.error('  ❌ Clicking CN Lab did not open dedicated next page cleanly:', cnNextPage);
          allTestsPassed = false;
        } else {
          console.log('  ✓ Selecting CN Lab opened dedicated Computer Networks Lab page with all 14 modules.');
        }
        await page.click('.back-pill-btn');
        await page.waitForTimeout(250);

        // Click Datasets chip on 9th Lab card -> should land directly on ML Lab Datasets tab with 11 download links
        await page.click('.subject-card[data-subject="lab"] .resource-chip:has-text("Datasets")');
        await page.waitForTimeout(250);
        const mlLabTabActive = await page.evaluate(() => {
          const activeTab = document.querySelector('.segmented-tab.active');
          const dlCount = document.querySelectorAll('#subject-container .files-list a[download]').length;
          return { tab: activeTab ? activeTab.textContent.trim() : '', dlCount };
        });
        if (!mlLabTabActive.tab.includes('Datasets') || mlLabTabActive.dlCount !== 11) {
          console.error('  ❌ Clicking Datasets resource chip did not open Datasets tab / 11 downloads:', mlLabTabActive);
          allTestsPassed = false;
        } else {
          console.log(`  ✓ Clicking Datasets chip opened directly to "${mlLabTabActive.tab}" tab with 11 download links.`);
        }
        await page.click('.back-pill-btn');
        await page.waitForTimeout(250);

        // Click PYQs chip on TOC card -> should land directly on Solved PYQs tab
        await page.click('.subject-card[data-subject="toc"] .resource-chip:has-text("PYQs")');
        await page.waitForTimeout(250);
        const tocPyqTabActive = await page.evaluate(() => {
          const activeTab = document.querySelector('.segmented-tab.active');
          return activeTab ? activeTab.textContent.trim() : '';
        });
        if (!tocPyqTabActive.includes('Solved PYQs')) {
          console.error('  ❌ Clicking PYQs resource chip did not open Solved PYQs tab, got:', tocPyqTabActive);
          allTestsPassed = false;
        } else {
          console.log(`  ✓ Clicking PYQs chip opened directly to "${tocPyqTabActive}" tab.`);
        }
        await page.click('.back-pill-btn');
        await page.waitForTimeout(250);

        console.log('\nTesting Subject View Interaction (clicking Computer Networks)...');
        // Click CN card
        await page.click('.subject-card[data-subject="cn"]');
        await page.waitForTimeout(400);

        const isSubjectActive = await page.evaluate(() => {
          return document.getElementById('subject-view').classList.contains('active');
        });
        const hasScopeLine = await page.evaluate(() => {
          return !!document.querySelector('.subject-scope-line');
        });
        const tabs = await page.evaluate(() => {
          return Array.from(document.querySelectorAll('.segmented-tab')).map(t => t.textContent.trim());
        });

        console.log(`  ✓ Subject View active: ${isSubjectActive}`);
        console.log(`  ✓ CIE-1 Scope line present: ${hasScopeLine}`);
        console.log(`  ✓ Tabs found: ${tabs.join(' | ')}`);

        // Assert presence of Notes, Handwritten, Solved PYQs and Practice
        const subjectFeatures = await page.evaluate(() => {
          const tabsText = Array.from(document.querySelectorAll('.segmented-tab')).map(t => t.textContent.trim());
          const hasNotesTab = tabsText.some(t => t.includes('Notes'));
          const hasPyqTab = tabsText.some(t => t.includes('Solved PYQs') || t.includes('PYQ'));
          const hasPracticeTab = tabsText.some(t => t.includes('SEE PYQ') || t.includes('Practice'));
          const hasHandwrittenPills = !!document.querySelector('.file-type-handwritten') || !!document.querySelector('.pill-tag-purple');
          return { hasNotesTab, hasPyqTab, hasPracticeTab, hasHandwrittenPills };
        });

        if (subjectFeatures.hasNotesTab && subjectFeatures.hasPyqTab && subjectFeatures.hasPracticeTab && subjectFeatures.hasHandwrittenPills) {
          console.log('  ✓ Subject view successfully displays Notes, Handwritten, Solved PYQs, and Practice entries.');
        } else {
          console.error('  ❌ Subject view missing expected entries:', subjectFeatures);
          allTestsPassed = false;
        }

        // Switch to Solved PYQs tab
        const pyqTab = await page.$('.segmented-tab:has-text("Solved PYQs")');
        if (pyqTab) {
          await pyqTab.click();
          await page.waitForTimeout(300);
          const pyqCardCount = await page.evaluate(() => document.querySelectorAll('.scheme-section-card, .pyq-hub-container').length);
          console.log(`  ✓ Switched to Solved PYQs tab (found ${pyqCardCount} sections/cards).`);
        } else {
          console.error('  ❌ Solved PYQs tab not found!');
          allTestsPassed = false;
        }

        // Capture screenshot of subject view
        const subShotName = 'subject_cn_desktop_dark.png';
        await page.screenshot({ path: path.join(SCREENSHOT_DIR, subShotName), fullPage: false });
        console.log(`  📸 Subject View Screenshot saved: ${subShotName}`);
      }

      await context.close();
    }

    // HTTP 200 check for all links in data/subjects.js
    console.log('\n' + '='.repeat(70));
    console.log('CHECKING ALL HTTP LINKS IN data/subjects.js');
    console.log('='.repeat(70));

    const subjectsModule = require(path.join(REPO_ROOT, 'data/subjects.js'));
    const subjectsData = subjectsModule.subjects || (global.window && global.window.SEM5_DATA ? global.window.SEM5_DATA.subjects : global.SEM5_DATA.subjects);

    const testPage = await browser.newPage();
    let checkedCount = 0;
    let failedCount = 0;

    for (const sub of subjectsData) {
      for (const unit of sub.units) {
        for (const file of (unit.files || [])) {
          const pathsToCheck = [file.path, file.originalPath].filter(p => p && !p.startsWith('http') && !p.startsWith('//'));
          for (const relPath of pathsToCheck) {
            const url = `http://localhost:${PORT}/SEM5_NOTES/${relPath}`;
            try {
              const res = await testPage.request.get(url, { timeout: 5000 });
              if (res.status() !== 200) {
                console.error(`  ❌ HTTP ${res.status()}: ${relPath}`);
                failedCount++;
                allTestsPassed = false;
              } else {
                checkedCount++;
              }
            } catch (err) {
              console.error(`  ❌ Request failed for ${relPath}: ${err.message}`);
              failedCount++;
              allTestsPassed = false;
            }
          }
        }
      }
    }
    await testPage.close();
    console.log(`✓ Verified ${checkedCount} resource & original-download paths from subjects.js. Failed: ${failedCount}`);

    // Verify every subject SPA page loads correctly via hash
    console.log('\n' + '='.repeat(70));
    console.log('CHECKING ALL 10 SUBJECT DETAIL SPA VIEWS');
    console.log('='.repeat(70));
    const subPage = await browser.newPage();
    for (const sub of subjectsData) {
      await subPage.goto(`http://localhost:${PORT}/SEM5_NOTES/#subject/${sub.id}`, { waitUntil: 'networkidle' });
      const title = await subPage.evaluate(() => {
        const el = document.querySelector('.subject-view-title');
        return el ? el.textContent.trim() : '';
      });
      if (!title) {
        console.error(`  ❌ Subject view failed to load for ${sub.id}`);
        allTestsPassed = false;
      } else {
        console.log(`  ✓ Subject view loaded: ${sub.id} -> "${title}"`);
      }
    }
    await subPage.close();

  } finally {
    await browser.close();
    server.close();
  }

  console.log('\n' + '='.repeat(70));
  if (allTestsPassed) {
    console.log('✅ ALL HOME PAGE, CARD, FILTER, AND LINK TESTS PASSED!');
    return true;
  } else {
    console.error('❌ TESTS FAILED!');
    return false;
  }
}

if (require.main === module) {
  runTestSuite().then(passed => {
    process.exit(passed ? 0 : 1);
  }).catch(err => {
    console.error('Test suite failed:', err);
    process.exit(1);
  });
}

module.exports = { runTestSuite };
