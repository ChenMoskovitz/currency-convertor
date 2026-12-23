import { test, expect } from '@playwright/test';
import {API_URL, createCurrency, createUser, deposit} from "./testData";

//TODO add failed deposit and withdrawal test


test('wallet 200 ok', async ({request}) => {
    const {id} = await createUser(request);
    const currency = await createCurrency(request);
    await deposit(request, id, currency, 300);
    const response = await request.get(`${API_URL}/wallet`, {params: {user_id: id}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data.wallet)).toBe(true);
    expect(typeof data.wallet[0].currency).toBe('string');
    expect(typeof data.wallet[0].amount).toBe('number');
    expect(data.wallet).toContainEqual({currency, amount: 300});
});

test('deposit 200 ok', async ({request}) => {
    const {id} = await createUser(request);
    const currency = await createCurrency(request);
    const response = await request.post(`${API_URL}/deposit`, {params: {user_id: id, currency, amount: 300}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data["user's wallet"])).toBe(true);
    const rows = data["user's wallet"];
    expect(Array.isArray(rows[0])).toBe(true);
    const row = rows[0]
    expect(typeof row[0]).toBe('number');
    expect(typeof row[1]).toBe('number');
    expect(typeof row[2]).toBe('string');
    expect(typeof row[3]).toBe('number');
    expect(row[2]).toBe(currency);
    expect(row[3]).toBe(300);
})

test('withdrawal 200 0k', async ({request}) => {
    const {id} = await createUser(request);
    const currency = await createCurrency(request);
    await deposit(request, id, currency, 300);
    const response = await request.post(`${API_URL}/withdrawal`, {params: {user_id: id, currency, amount: 100}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data["user's wallet"])).toBe(true);
    const rows = data["user's wallet"];
    expect(Array.isArray(rows[0])).toBe(true);
    const row = rows[0]
    expect(typeof row[0]).toBe('number');
    expect(typeof row[1]).toBe('number');
    expect(typeof row[2]).toBe('string');
    expect(typeof row[3]).toBe('number');
    expect(row[3]).toBe(200);
})

test('convert in wallet 200 0k', async ({request}) => {
    const {id} = await createUser(request);
    const fromCurrency = await createCurrency(request, 2);
    const toCurrency = await createCurrency(request, 4);
    await deposit(request, id, fromCurrency, 300);
    const response = await request.post(`${API_URL}/convert_in_wallet`, {
        params: {user_id: id, from_currency: fromCurrency, to_currency: toCurrency, amount: 300},
    });
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(Array.isArray(data.wallet)).toBe(true);
    const rows = data.wallet;
    expect(Array.isArray(rows[0])).toBe(true);
    const row = rows[0]
    expect(typeof row[0]).toBe('number');
    expect(typeof row[1]).toBe('number');
    expect(typeof row[2]).toBe('string');
    expect(typeof row[3]).toBe('number');
    expect(rows.map((r: unknown[]) => r[2])).toContain(toCurrency);
})
