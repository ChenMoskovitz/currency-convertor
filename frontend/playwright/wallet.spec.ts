import {expect, test} from '@playwright/test'
import {Wallet} from "./walletPage";
import {createCurrency, createUser, deposit} from "./testData";


// SETUP (open page for every test)
test.beforeEach(async ({ page }) => {
    await page.goto('/');
});

test ('show wallet', async ({page, request}) => {
    const {id} = await createUser(request);
    const code = await createCurrency(request);
    await deposit(request, id, code, 100);
    const wallet = new Wallet(page);
    await wallet.showWallet(id)
    await expect(page.getByTestId("user's wallet")).toContainText(`${code} - 100`);
})
test ('deposit', async ({page, request}) => {
    const {id} = await createUser(request);
    const code = await createCurrency(request);
    const wallet = new Wallet(page);
    await wallet.deposit(id, code, 100)
    await expect(page.getByTestId("deposit-results")).toContainText(`${code}: 100`);
})
test ('withdrawal', async ({page, request}) => {
    const {id} = await createUser(request);
    const code = await createCurrency(request);
    await deposit(request, id, code, 200);
    const wallet = new Wallet(page);
    await wallet.withdrawal(id, code, 50)
    await expect(page.getByTestId("withdrawal-results")).toContainText(`${code}: 150`);
})
