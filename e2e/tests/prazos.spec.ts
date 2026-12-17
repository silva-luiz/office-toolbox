import { expect, test } from '@playwright/test'

test('calculates a deadline end to end', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: /Calculadora de prazos/ }).click()

  await page.getByLabel('Data inicial').fill('2026-07-08')
  await page.getByLabel('Quantidade de dias').fill('1')
  await page.getByLabel('Estado').selectOption('SP')
  await page.getByRole('button', { name: 'Calcular prazo' }).click()

  await expect(page.getByText('10/07/2026')).toBeVisible()
  await expect(page.getByText('Revolução Constitucionalista de 1932')).toBeVisible()
})

test('reloading a tool page works (SPA fallback)', async ({ page }) => {
  await page.goto('/ferramentas/prazos')

  await expect(page.getByRole('heading', { name: 'Calculadora de prazos' })).toBeVisible()
})
