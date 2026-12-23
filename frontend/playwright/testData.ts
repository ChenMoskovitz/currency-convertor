import {APIRequestContext, expect} from "@playwright/test";

// Helpers that create the data a UI test needs through the backend API,
// so every test sets up its own state and doesn't depend on other tests or on existing data.

export const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

// Random letters, so parallel and repeated runs never collide (the backend upper-cases codes).
function randomLetters(length: number): string {
    const letters = "abcdefghijklmnopqrstuvwxyz";
    return Array.from({length}, () => letters[Math.floor(Math.random() * letters.length)]).join("");
}

export function uniqueCurrencyCode(): string {
    return ("UI" + randomLetters(5)).toUpperCase();
}

export async function createCurrency(request: APIRequestContext, rate = 3): Promise<string> {
    const code = uniqueCurrencyCode();
    const response = await request.post(`${API_URL}/add_currency`, {params: {currency: code, rate}});
    expect(response.status()).toBe(200);
    return code;
}

// Returns the new user's id and last name (the backend title-cases names).
export async function createUser(request: APIRequestContext): Promise<{ id: string; lastName: string }> {
    const lastName = "Ui" + randomLetters(6);
    const response = await request.post(`${API_URL}/add_user`, {params: {first_name: "Test", last_name: lastName}});
    expect(response.status()).toBe(200);
    const data = await response.json();
    return {id: String(data["User Id"]), lastName};
}

export async function deposit(request: APIRequestContext, userId: string, currency: string, amount: number) {
    const response = await request.post(`${API_URL}/deposit`, {params: {user_id: userId, currency, amount}});
    expect(response.status()).toBe(200);
}
