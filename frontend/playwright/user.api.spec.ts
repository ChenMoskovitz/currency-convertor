import { test, expect } from '@playwright/test';
import {API_URL, createUser} from "./testData";

test('get users 200 OK', async ({ request }) => {
    await createUser(request);
    const response = await request.get(`${API_URL}/get_all_users`);
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(data).toBeDefined();
    expect(Array.isArray(data)).toBe(true);
    expect(data.length).toBeGreaterThan(0);
});
test('add user 200 OK', async ({ request }) => {
    const response = await request.post(`${API_URL}/add_user`, {params: {first_name: 'Test', last_name: 'Name'}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data)).toBe(false);
    expect(data.Message).toBe('new user added');
    expect(data['User Id']).toBeDefined();
    expect(data['First Name']).toBe('Test');
    expect(data['Last Name']).toBe('Name');
})
test('get user 200 OK', async ({ request }) => {
    const {id, lastName} = await createUser(request);
    const response = await request.get(`${API_URL}/get_user`, {params: {user_id: id}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data)).toBe(false);
    expect(data.id).toBe(Number(id));
    expect(data.first_name).toBeDefined();
    expect(data.last_name).toBe(lastName);
})
