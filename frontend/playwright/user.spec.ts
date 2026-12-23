import {expect, test} from '@playwright/test'
import {User} from "./userPage";
import {createUser} from "./testData";


// SETUP (open page for every test)
test.beforeEach(async ({ page }) => {
    await page.goto('/');
});

test ('show users', async ({page, request}) => {
    const {lastName} = await createUser(request);
    const user = new User(page);
    await user.clickShowUser()
    await expect(page.getByTestId("users-list")).toContainText(lastName);
})
test ('add user', async ({page}) => {
    const user = new User(page);
    await user.addUser("test", "user")
    const newUser = page.getByTestId("new-user");
    await expect(newUser).toContainText("new user added");
    await expect(newUser).toContainText("first name: Test");
    await expect(newUser).toContainText("last name: User");
})
test ('show user', async ({page, request}) => {
    const {id, lastName} = await createUser(request);
    const user = new User(page);
    await user.showUser(id)
    await expect(page.getByTestId("user")).toContainText(lastName);
})
