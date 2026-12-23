import { test, expect } from '@playwright/test';
import {API_URL, createCurrency, uniqueCurrencyCode} from "./testData";

test ('get convert 200 OK', async ({request}) => {
    const fromCurrency = await createCurrency(request, 2);
    const toCurrency = await createCurrency(request, 4);
    const response = await request.get(`${API_URL}/convert`, {
        params: {from_currency: fromCurrency, to_currency: toCurrency, amount: 300},
    });
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toEqual('object');
    expect(data).not.toBe(undefined);
    expect(Array.isArray(data)).toBe(false);
    expect(data).toHaveProperty('from currency');
    expect(data).toHaveProperty('to currency');
    expect(data).toHaveProperty('amount');
    expect(data).toHaveProperty('converted_amount');
})

test ('get currencies 200 OK', async ({ request }) => {
    const code = await createCurrency(request);
    const response = await request.get(`${API_URL}/currencies`);
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(Array.isArray(data.currencies)).toBe(true);
    expect(data.currencies.length).toBeGreaterThan(0);
    const currency = data.currencies[0];
    expect(Array.isArray(currency)).toBe(true);
    expect(typeof currency[0]).toBe('string');
    expect(typeof currency[1]).toBe('number');
    expect(data.currencies.map(([c]: [string, number]) => c)).toContain(code);
})

test('get rates 200 OK', async ({ request }) => {
    const mainCurrency = await createCurrency(request, 2);
    await createCurrency(request, 4);
    const response = await request.get(`${API_URL}/rates`, {params: {main_currency: mainCurrency}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data.rates).toBe('object');
    const conversion_rate = Object.entries(data.rates);
    const [pair, rate] = conversion_rate[0];
    expect(typeof pair).toBe('string');
    expect(typeof rate).toBe('number');
})

test ('add currency 200 OK', async ({ request }) => {
    const code = uniqueCurrencyCode();
    const response = await request.post(`${API_URL}/add_currency`, {params: {currency: code, rate: 2}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    const currencies = data['All currencies'];
    expect(Array.isArray(currencies)).toBe(true);
    if (currencies.length > 0) {
        const [code, rate] = currencies[0];
        expect(typeof code).toBe('string');
        expect(typeof rate).toBe('number');
    }
    expect(currencies).toContainEqual([code, 2]);
})

test ('update currency 200 OK', async ({ request }) => {
    const currency = await createCurrency(request, 2);
    const response = await request.put(`${API_URL}/update_currency`, {params: {currency, new_rate: 3}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(data).toHaveProperty('message');
    expect(data).toHaveProperty('All currencies');
    expect(typeof data.message).toBe('string');
    expect(Array.isArray(data['All currencies'])).toBe(true);
    expect(data.message.toLowerCase()).toContain(currency.toLowerCase());
    expect(data.message.toLowerCase()).toContain('updated');
    for (const item of data['All currencies']) {
        expect(Array.isArray(item)).toBe(true);
        expect(item).toHaveLength(2);
        const [code, rate] = item;
        expect(typeof code).toBe('string');
        expect(typeof rate).toBe('number');
    }
    expect(data['All currencies']).toContainEqual([currency, 3]);
})

test ('delete currency 200 OK', async ({ request }) => {
    const deletedCurrency = await createCurrency(request);
    const response = await request.delete(`${API_URL}/delete_currency`, {params: {currency: deletedCurrency}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    expect(typeof data).toBe('object');
    expect(data).toHaveProperty('message');
    expect(data).toHaveProperty('All currencies');
    expect(typeof data.message).toBe('string');
    expect(Array.isArray(data["All currencies"])).toBe(true);
    expect(data.message.toLowerCase()).toContain(deletedCurrency.toLowerCase());
    for (const item of data["All currencies"]) {
        expect(Array.isArray(item)).toBe(true);
        expect(item).toHaveLength(2);

        const [code, rate] = item;
        expect(typeof code).toBe('string');
        expect(typeof rate).toBe('number');
        expect(code).not.toBe(deletedCurrency);
    }
})
