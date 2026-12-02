import { expect, test, type Page } from '@playwright/test'

const PASSWORD = 'Train@2026'

async function signIn(page: Page, user: string) {
  await page.goto('/login')
  await page.getByLabel('User name').fill(user)
  await page.getByLabel('Password').fill(PASSWORD)
  await page.getByRole('button', { name: 'Continue' }).click()
  await page.getByRole('button', { name: 'Sign in' }).click()
  await expect(page.getByRole('button', { name: user })).toBeVisible({ timeout: 60_000 })
}

test('stores sees Materials and MIS and opens the dashboard', async ({ page }) => {
  await signIn(page, 'stores')
  await expect(page.getByRole('link', { name: 'Materials' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'MIS' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Sales' })).toHaveCount(0)
  await page.getByRole('link', { name: 'Materials' }).click()
  await page.getByRole('main').getByRole('link', { name: 'Dashboard', exact: true }).click()
  await expect(page.getByText('Purchase order value, this month against last month to the same day')).toBeVisible()
})

test('a view granted by admin shows up for sales after a refresh', async ({ browser }) => {
  const salesContext = await browser.newContext()
  const adminContext = await browser.newContext()
  const sales = await salesContext.newPage()
  const admin = await adminContext.newPage()
  await signIn(sales, 'sales')
  await sales.goto('/sales')
  await expect(sales.getByRole('link', { name: 'OA Approval' })).toHaveCount(0)

  await signIn(admin, 'admin')
  await admin.goto('/admin/rightsmanagement')
  await admin.getByLabel('Role').selectOption({ label: 'SALES' })
  await admin.getByLabel('Module', { exact: true }).selectOption({ label: 'Sales' })
  await admin.getByLabel('Unit').selectOption({ index: 1 })
  const box = admin.getByRole('checkbox', { name: 'OA Approval view' })
  await expect(box).toBeVisible()
  if (!(await box.isChecked())) await box.check()
  await admin.getByRole('textbox', { name: 'Reason' }).fill('Let sales see OA approval')
  await Promise.all([
    admin.waitForResponse(
      (response) =>
        response.url().includes('/api/admin/rights/grid/') && response.request().method() === 'POST',
    ),
    admin.getByRole('button', { name: 'Save' }).click(),
  ])

  await sales.reload()
  await expect(sales.getByRole('link', { name: 'OA Approval' })).toBeVisible()
  await salesContext.close()
  await adminContext.close()
})
