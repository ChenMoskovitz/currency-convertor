import {expect, test} from '@playwright/test'
import {Bank} from "./bankPage";
import {createCurrency, uniqueCurrencyCode} from "./testData";

// SETUP (open page for every test)
test.beforeEach(async ({ page }) => {
    await page.goto('/');
});

test ('show currencies', async ({page, request}) => {
    const code = await createCurrency(request);
    const bank = new Bank(page);
    await bank.clickShowCurrencies()
    await expect(page.getByTestId("currency-list")).toContainText(code);
})
test ('show rates', async ({page, request}) => {
    const mainCurrency = await createCurrency(request, 2);
    const otherCurrency = await createCurrency(request, 4);
    const bank = new Bank(page);
    await bank.showRates(mainCurrency)
    await expect(page.getByTestId("show-rates-result")).toContainText(`${mainCurrency} to ${otherCurrency}: 0.5`);
})
test ('add currency', async ({page}) => {
    const code = uniqueCurrencyCode();
    const bank = new Bank(page);
    await bank.clickAddCurrency(code, 5)
    await expect(page.getByTestId("add-currency-result")).toContainText(`${code} - 5`);
})
test ('delete currency', async ({page, request}) => {
    const codeToDelete = await createCurrency(request);
    const codeToKeep = await createCurrency(request);
    const bank = new Bank(page);
    await bank.clickDeleteCurrency(codeToDelete)
    const result = page.getByTestId("delete-currency-result");
    await expect(result).toContainText(codeToKeep);
    await expect(result).not.toContainText(codeToDelete);
})
test ('update currency', async ({page, request}) => {
    const code = await createCurrency(request, 3);
    const bank = new Bank(page);
    await bank.clickUpdateCurrency(code, 4)
    await expect(page.getByTestId("update-currency-result")).toContainText(`${code} - 4`);
})
test ('convert in bank', async ({page, request}) => {
    const code = await createCurrency(request);
    const bank = new Bank(page);
    await bank.convertInBank(code, code, 100)
    await expect(page.getByTestId("convert-in-bank-result")).toContainText("converted amount: 100");
})
