import { expect, test, type Page } from '@playwright/test';
import path from 'node:path';

// Deterministic browser fixtures; the separate Python suite tests the real API,
// upload/extraction pipeline, database and ownership boundaries.
const text = 'SYNTHETIC TRAINING DOCUMENT — NOT A REAL MEDICAL RECORD\nExample Laboratory Report\nCollection date: 2026-05-18\nHemoglobin: 13.8 g/dL\nWhite blood cells: 6.2 x10^9/L\nPlatelets: 250 x10^9/L';
const source = { page_number: 1, excerpt: 'Hemoglobin: 13.8 g/dL' };

async function fixtureAPI(page: Page, failedExtraction = false) {
  let uploaded = failedExtraction;
  let extracted = false;
  let summarized = false;
  let messages: object[] = [];
  const report = () => ({ id: 1, original_filename: 'synthetic_lab_report.pdf', file_type: 'pdf', status: summarized ? 'AI_ANALYSIS_COMPLETED' : extracted ? 'OCR_COMPLETED' : failedExtraction ? 'OCR_FAILED' : 'UPLOADED', uploaded_at: '2026-12-09T09:00:00Z', has_ocr_result: extracted || failedExtraction, has_ai_analysis: summarized });
  const ocr = () => ({ id: 1, report_id: 1, status: extracted ? 'COMPLETED' : 'FAILED', extracted_text: extracted ? text : null, page_results: extracted ? [{ page_number: 1, text, method: 'native_text' }] : [], error_message: extracted ? null : 'The scan could not be read. Try extraction again.', started_at: null, completed_at: null });
  const analysis = () => ({ id: 1, report_id: 1, status: 'COMPLETED', summary: 'This synthetic laboratory report records a complete blood count collected on 18 May 2026.', key_findings: ['Hemoglobin is recorded as 13.8 g/dL.', 'The report lists white blood cells and platelet measurements.'], risk_flags: [], recommendations: [], limitations: ['Fictional sample values; no clinical interpretation.'], supporting_excerpts: [source], disclaimer: 'A reading aid, not a diagnosis. Review the original report.', error_message: null, started_at: null, completed_at: null });
  await page.route('http://127.0.0.1:8013/**', async route => {
    const request = route.request();
    const url = new URL(request.url());
    const endpoint = url.pathname;
    const post = request.method() === 'POST';
    let response: unknown;
    if (endpoint === '/api/auth/register') {
      expect(request.postDataJSON().full_name).toBe('Portfolio Reviewer');
      response = { message: 'User created', user_id: 1 };
    } else if (endpoint === '/api/auth/login') response = { access_token: 'browser-fixture-token', token_type: 'bearer' };
    else if (endpoint === '/api/dashboard') response = {
      total_reports: uploaded ? 1 : 0, reports_by_status: [], ocr_completed_count: extracted ? 1 : 0, ocr_failed_count: 0,
      ai_analysis_completed_count: summarized ? 1 : 0, ai_analysis_failed_count: 0, reports_with_risk_flags_count: 0,
      recent_reports: uploaded ? [report()] : [], latest_completed_analyses: summarized ? [{ report_id: 1, original_filename: report().original_filename, summary: analysis().summary, risk_flags: [], completed_at: '2026-12-09T09:05:00Z' }] : [],
    };
    else if (endpoint === '/api/reports/upload') {
      expect(request.headers().authorization).toBe('Bearer browser-fixture-token');
      uploaded = true;
      response = report();
    } else if (endpoint === '/api/reports') response = { items: uploaded ? [report()] : [], total: uploaded ? 1 : 0, page: 1, page_size: 10, total_pages: 1 };
    else if (endpoint === '/api/reports/1') response = report();
    else if (endpoint.endsWith('/ocr')) {
      if (post) extracted = true;
      response = ocr();
    } else if (endpoint.endsWith('/analysis')) {
      if (post) summarized = true;
      response = analysis();
    } else if (endpoint.endsWith('/chat')) {
      if (post) {
        messages = [{ id: 1, role: 'user', content: request.postDataJSON().question, sources: [] }, { id: 2, role: 'assistant', content: 'The report records hemoglobin as 13.8 g/dL (page 1).', sources: [source] }];
        response = { answer: 'The report records hemoglobin as 13.8 g/dL (page 1).', sources: [source] };
      } else response = messages;
    } else throw new Error('Unexpected fixture API request: ' + endpoint);
    await route.fulfill({ json: response });
  });
}

test('register, upload, extraction, summary sources, chat and archive', async ({ page }, info) => {
  await fixtureAPI(page);
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Welcome back.' })).toBeVisible();
  await page.screenshot({ path: `../docs/screenshots/${info.project.name}-signin.png`, fullPage: true });
  await page.getByRole('button', { name: 'Create account', exact: true }).click();
  await page.getByLabel('Full name').fill('Portfolio Reviewer');
  await page.getByLabel('Email', { exact: true }).fill('reviewer@example.com');
  await page.getByLabel('Password', { exact: true }).fill('Synthetic-pass-123');
  await page.getByRole('button', { name: 'Create your workspace' }).focus();
  await page.keyboard.press('Enter');
  await expect(page.getByText('Your archive starts here.')).toBeVisible();
  await page.getByRole('link', { name: 'Add a report' }).click();
  await page.getByLabel('Choose a medical report PDF or image').setInputFiles(path.resolve('../samples/synthetic_lab_report.pdf'));
  await page.getByRole('button', { name: 'Upload', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Run AI Analysis' })).toBeDisabled();
  await page.getByRole('button', { name: 'Run OCR', exact: true }).click();
  await expect(page.getByText('PDF text extraction')).toBeVisible();
  await page.getByRole('button', { name: 'Run AI Analysis' }).click();
  await expect(page.getByText('Supporting report excerpts')).toBeVisible();
  const summary = page.locator('details summary').first();
  await summary.focus();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('blockquote')).toContainText('13.8 g/dL');
  await page.getByLabel('Question about report').fill('What is the hemoglobin value?');
  await page.getByLabel('Question about report').press('Enter');
  await expect(page.getByText('The report records hemoglobin as 13.8 g/dL (page 1).')).toBeVisible();
  await page.locator('details summary').last().click();
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: `../docs/screenshots/${info.project.name}-report.png`, fullPage: true });
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  await page.getByRole('link', { name: 'Dashboard', exact: true }).click();
  await expect(page.getByText('Recent summaries')).toBeVisible();
  await page.screenshot({ path: `../docs/screenshots/${info.project.name}-dashboard.png`, fullPage: true });
  await page.getByRole('link', { name: 'Reports', exact: true }).click();
  await expect(page.getByRole('link', { name: 'synthetic_lab_report.pdf', exact: true }).first()).toBeVisible();
  await page.getByRole('button', { name: 'Logout' }).click();
  await expect(page.getByRole('heading', { name: 'Welcome back.' })).toBeVisible();
});

test('failed extraction can be retried', async ({ page }) => {
  await fixtureAPI(page, true);
  await page.addInitScript(() => localStorage.setItem('medisense_access_token', 'browser-fixture-token'));
  await page.goto('/reports/1');
  await expect(page.getByText('The scan could not be read. Try extraction again.')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Run AI Analysis' })).toBeDisabled();
  await page.getByRole('button', { name: 'Run OCR', exact: true }).click();
  await expect(page.getByText('PDF text extraction')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Run AI Analysis' })).toBeEnabled();
});

test('sign-in loading and error remain accessible', async ({ page }) => {
  let finish!: () => void;
  const gate = new Promise<void>(resolve => { finish = resolve; });
  await page.route('**/api/auth/login', async route => {
    await gate;
    await route.fulfill({ status: 401, json: { detail: 'Invalid email or password.' } });
  });
  await page.goto('/login');
  await page.getByLabel('Email', { exact: true }).fill('reviewer@example.com');
  await page.getByLabel('Password', { exact: true }).fill('incorrect');
  await page.getByRole('button', { name: 'Log in to workspace' }).click();
  await expect(page.getByRole('button', { name: 'Opening your workspace' })).toBeDisabled();
  finish();
  await expect(page.getByRole('alert')).toContainText('Invalid email or password.');
});
