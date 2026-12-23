from http.client import responses
from numbers import Number
#TODO add a var that will catch a currency that exist, and one that catch deleted currency so
# that I can test the response for one that does exist and the response for what it doesn't
import sys
from pathlib import Path



ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

import os
import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

# DB_PATH = init_test_db()
# os.environ["DB_PATH"] = "tests/test_db.db"

# from main import app
# client = TestClient(app)

VALID_CURRENCY = "TST"
INVALID_CURRENCY = "INVAL"

# setup
def ensure_currency(code="TST", rate=3):
    client.post("/add_currency", params={"currency": code, "rate": rate})

# USER
# get all users
def test_get_all_users():
    response = client.get("/get_all_users")
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, list)
    if data:
        assert len(data[0]) == 3
        user_id, first_name, last_name = data[0]
        assert isinstance(user_id, int)
        assert isinstance(first_name, str)
        assert isinstance(last_name, str)
# get a user
def test_get_user():
    # first, ensure that user with ID 1 exists
    ret = client.post("/add_user", params={"first_name": "First", "last_name":"Last"})
    assert ret.status_code == 200
    new_user_id = ret.json()["User Id"]
    # get the id of the new user
    response = client.get("/get_user", params={"user_id": new_user_id})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert data["id"] == new_user_id
    assert isinstance(data["first_name"], str)
    assert isinstance(data["last_name"], str)
# add a user
def test_add_user():
    first_name = "Testing"
    last_name = "Test"
    response = client.post("/add_user", params={"first_name": first_name, "last_name":last_name})

    data = response.json()
    assert response.status_code == 200

    assert isinstance(data, dict)
    assert "Message" in data
    assert "User Id" in data
    assert "First Name" in data
    assert "Last Name" in data
    assert data["First Name"] == first_name
    assert data["Last Name"] == last_name
    assert isinstance(data["Message"], str)
    assert isinstance(data["User Id"], int)
    assert isinstance(data["First Name"], str)
    assert isinstance(data["Last Name"], str)

# BANK
# convert
def test_get_convert_same_currency():
    # make shure the currency exists
    res = client.post("/add_currency", params={"currency": VALID_CURRENCY, "rate": 3})
    assert res.status_code in(200, 400)  # 400 if already exists
    response = client.get("/convert",
                          params={"from_currency": VALID_CURRENCY,
                                  "to_currency": VALID_CURRENCY,
                                  "amount": 100})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "from currency" in data
    assert "to currency" in data
    assert "amount" in data
    assert "converted_amount" in data
    assert data["converted_amount"] == 100
    assert isinstance(data["from currency"], str)
    assert isinstance(data["to currency"], str)
    assert isinstance(data["amount"], (int, float))
    assert isinstance(data["converted_amount"], (int, float))
    assert data["from currency"] == VALID_CURRENCY
    assert data["to currency"] == VALID_CURRENCY
    assert data["amount"] == 100

def test_get_convert_valid_to_valid():
    added_currency_a = client.post("/add_currency", params={"currency": "AAA", "rate": 2})
    assert added_currency_a.status_code in (200, 400)
    added_currency_b = client.post("/add_currency", params={"currency": "BBB", "rate": 4})
    assert added_currency_b.status_code in (200, 400)
    response = client.get(
        "/convert",
        params={
            "from_currency": "AAA",
            "to_currency": "BBB",
            "amount": 100,
        },
    )
    data = response.json()
    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "from currency" in data
    assert "to currency" in data
    assert "amount" in data
    assert "converted_amount" in data
    assert isinstance(data["from currency"], str)
    assert isinstance(data["to currency"], str)
    assert isinstance(data["amount"], (int, float))
    assert isinstance(data["converted_amount"], (int, float))
    assert data["from currency"] == "AAA"
    assert data["to currency"] == "BBB"
    assert data["amount"] == 100
    assert data["converted_amount"] == 200


def test_get_convert_invalid_to_valid():
    response = client.get("/convert",
                          params={"from_currency": INVALID_CURRENCY,
                                  "to_currency": VALID_CURRENCY,
                                  "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data

def test_get_convert_valid_to_invalid():
    response = client.get("/convert",
                          params={"from_currency": VALID_CURRENCY,
                                  "to_currency": INVALID_CURRENCY,
                                  "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data

def test_get_convert_invalid_to_invalid():
    response = client.get("/convert",
                          params={"from_currency": INVALID_CURRENCY,
                                  "to_currency": INVALID_CURRENCY,
                                  "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data

# get all currencies
def test_get_currencies():
    response = client.get("/currencies")
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "currencies" in data
    assert isinstance(data["currencies"], list)
    if data["currencies"]:
        assert len(data["currencies"][0]) == 2
        currency_code, rate = data["currencies"][0]
        assert isinstance(currency_code, str)
        assert isinstance(rate, (int, float))
# add a currency
def test_add_currency():
    currency_to_add = "TEST_ADD"
    response = client.post("/add_currency", params={"currency": currency_to_add, "rate": 3})
    data = response.json()

    assert response.status_code in (200, 400)  # 400 if already exists
    if response.status_code == 200:
        assert data is not None
        assert isinstance(data, dict)
        assert "All currencies" in data
        assert isinstance(data["All currencies"], list)
        if data["All currencies"]:
            currency, rate = data["All currencies"][0]
            assert isinstance(currency, str)
            assert isinstance(rate, (int, float))
        currencies = data["All currencies"]

        assert any(
            currency == currency_to_add
            for currency, rate in currencies
        )
    else:
        assert data is not None
        assert isinstance(data, dict)
        assert "detail" in data
# rates
def test_get_rates_valid():
    ensure_currency(VALID_CURRENCY)
    response = client.get("/rates", params={"main_currency": VALID_CURRENCY})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "rates" in data
    assert isinstance(data["rates"], dict)
    if data["rates"]:
        pair, rate = next(iter(data["rates"].items()))
        assert isinstance(pair, str)
        assert isinstance(rate, (int, float))

def test_get_rates_invalid():
    response = client.get("/rates", params={"main_currency": INVALID_CURRENCY})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data
    assert data["detail"] == "Invalid main currency"

# update currency
def test_update_currency_valid():
    response = client.put("/update_currency", params={"currency": VALID_CURRENCY, "new_rate": 5})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "message" in data
    assert "All currencies" in data
    assert isinstance(data["message"], str)
    assert isinstance(data["All currencies"], list)

def test_update_currency_invalid():
    response = client.put("/update_currency", params={"currency": INVALID_CURRENCY, "new_rate": 5})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data

# delete currency
def test_delete_currency_valid():
    response = client.delete("/delete_currency", params={"currency": VALID_CURRENCY})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "message" in data
    assert "All currencies" in data
    assert isinstance(data["message"], str)
    assert isinstance(data["All currencies"], list)
    for currency_code, _ in data["All currencies"]:
        assert currency_code != VALID_CURRENCY

def test_delete_currency_invalid():
    response = client.delete("/delete_currency", params={"currency": INVALID_CURRENCY})
    data = response.json()

    assert response.status_code == 400
    assert data is not None
    assert isinstance(data, dict)
    assert "detail" in data
    assert data["detail"] == "DB error"

# WALLET
# get wallet
def test_get_wallet(adding_user):
    user_id = adding_user
    response = client.get("/wallet", params={"user_id": user_id})
    data = response.json()

    assert response.status_code == 200
    assert data is not None
    assert isinstance(data, dict)
    assert "user_id" in data
    assert "wallet" in data
    assert isinstance(data["wallet"], list)
# deposit
def test_deposit_valid():
    # make user the currency exists
    res_user = client.post("/add_user", params={"first_name": "Dep", "last_name":"User"})
    assert res_user.status_code == 200
    user_id = res_user.json()["User Id"]
    # make shure the currency exists
    res_currency = client.post("/add_currency", params={"currency": VALID_CURRENCY, "rate": 3})
    assert res_currency.status_code in (200, 400)  # 400 if already exists

    response = client.post("/deposit", params={"user_id": 1, "currency": VALID_CURRENCY, "amount": 100})
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, dict)
    assert "user's wallet" in data
    assert isinstance(data["user's wallet"], list)

def test_deposit_invalid_currency():
    response = client.post("/deposit", params={"user_id": 1, "currency": INVALID_CURRENCY, "amount": 100})

    data = response.json()
    assert response.status_code == 400
    assert isinstance(data, dict)
    assert "detail" in data

def test_deposit_invalid_user():
    # Make sure the currency exists
    res = client.post("/add_currency", params={"currency": VALID_CURRENCY, "rate": 3})
    assert res.status_code in (200, 400)

    response = client.post("/deposit", params={"user_id": 99999, "currency": VALID_CURRENCY, "amount": 100})

    data = response.json()
    assert response.status_code == 404
    assert isinstance(data, dict)
    assert "detail" in data
    assert data["detail"] == "User does not exist"

# withdrawal
def test_withdrawal_valid(adding_user, adding_currency):
    user_id = adding_user
    currency = adding_currency
    deposit = client.post("/deposit", params={"user_id": user_id, "currency": currency, "amount": 100})
    assert deposit.status_code == 200

    response = client.post("/withdrawal", params={"user_id": user_id, "currency": currency, "amount": 100})
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, dict)
    assert "user's wallet" in data
    assert isinstance(data["user's wallet"], list)

def test_withdrawal_invalid():
    response = client.post("/withdrawal", params={"user_id": 1, "currency": INVALID_CURRENCY, "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert isinstance(data, dict)
    assert "detail" in data

def test_withdrawal_more_than_balance(adding_user, adding_currency):
    user_id = adding_user
    currency = adding_currency
    deposit = client.post("/deposit", params={"user_id": user_id, "currency": currency, "amount": 100})
    assert deposit.status_code == 200

    response = client.post("/withdrawal", params={"user_id": user_id, "currency": currency, "amount": 150})

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"
    # the balance must not change
    wallet = client.get("/wallet", params={"user_id": user_id}).json()["wallet"]
    assert wallet == [{"currency": currency, "amount": 100}]

def test_withdrawal_from_empty_wallet(adding_user, adding_currency):
    user_id = adding_user
    currency = adding_currency

    response = client.post("/withdrawal", params={"user_id": user_id, "currency": currency, "amount": 50})

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"
    wallet = client.get("/wallet", params={"user_id": user_id}).json()["wallet"]
    assert wallet == []

def test_withdrawal_negative_amount(adding_user, adding_currency):
    user_id = adding_user
    currency = adding_currency

    response = client.post("/withdrawal", params={"user_id": user_id, "currency": currency, "amount": -100})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid amount"
    # a negative withdrawal must not add money
    wallet = client.get("/wallet", params={"user_id": user_id}).json()["wallet"]
    assert wallet == []
# convert in wallet
def test_convert_in_wallet_valid_valid(adding_user, adding_currency):
    # make shure the user and currency exists using the fixtures
    user_id = adding_user
    currency_id = adding_currency
    # adding currency b:
    add_currency_response = client.post("/add_currency", params={"currency": "VALID_CURRENCY_B", "rate": 4})
    # Ensure destination currency exists.
    # 200 = created, 400 = already exists.
    assert add_currency_response.status_code in (200, 400)
    # deposit some funds to convert
    deposit = client.post("/deposit", params={"user_id": user_id, "currency": currency_id, "amount": 500})
    assert deposit.status_code == 200

    response = client.post("/convert_in_wallet",
               params={"user_id": user_id,
                       "from_currency": currency_id,
                       "to_currency": "VALID_CURRENCY_B",
                       "amount": 100})
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, dict)
    assert "user_id" in data
    assert "wallet" in data
    assert isinstance(data["wallet"], list)
    assert any(
        wallet[2] == "VALID_CURRENCY_B"
        for wallet in data["wallet"]
    )

def test_convert_in_wallet_valid_different_valid(adding_user, adding_currency):
    VALID_CURRENCY_B = "BBB"
    # ensure user exists
    user_id = adding_user
    # ensure currencies exist
    currency_a = adding_currency
    client.post("/add_currency", params={"currency": VALID_CURRENCY_B, "rate": 4})
    # deposit first currency
    client.post("/deposit", params={
        "user_id": user_id,
        "currency": currency_a,
        "amount": 100
    })
    # convert in wallet
    response = client.post("/convert_in_wallet", params={
        "user_id": user_id,
        "from_currency": currency_a,
        "to_currency": VALID_CURRENCY_B,
        "amount": 50
    })
    assert response.status_code == 200

def test_convert_in_wallet_invalid_valid(adding_user, adding_currency):
    user_id = adding_user
    currency_b = adding_currency
    response = client.post("/convert_in_wallet",
                           params={"user_id": user_id,
                                   "from_currency": INVALID_CURRENCY,
                                   "to_currency": currency_b,
                                   "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert isinstance(data, dict)
    assert "detail" in data

def test_convert_in_wallet_valid_invalid(adding_user, adding_currency):
    user_id = adding_user
    currency_a = adding_currency
    response = client.post("/convert_in_wallet",
                           params={"user_id": user_id,
                                   "from_currency": currency_a,
                                   "to_currency": INVALID_CURRENCY,
                                   "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert isinstance(data, dict)
    assert "detail" in data

def test_convert_in_wallet_invalid_invalid(adding_user):
    user_id = adding_user
    response = client.post("/convert_in_wallet",
                           params={"user_id": user_id,
                                   "from_currency": INVALID_CURRENCY,
                                   "to_currency": INVALID_CURRENCY,
                                   "amount": 100})
    data = response.json()

    assert response.status_code == 400
    assert isinstance(data, dict)
    assert "detail" in data


def test_convert_in_wallet_more_than_balance(adding_user, adding_currency):
    user_id = adding_user
    from_currency = adding_currency
    to_currency = "BBB"
    client.post("/add_currency", params={"currency": to_currency, "rate": 4})
    deposit = client.post("/deposit", params={"user_id": user_id, "currency": from_currency, "amount": 100})
    assert deposit.status_code == 200

    response = client.post("/convert_in_wallet", params={
        "user_id": user_id,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": 1000
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"
    # nothing may change: no money taken, no money created
    wallet = client.get("/wallet", params={"user_id": user_id}).json()["wallet"]
    assert wallet == [{"currency": from_currency, "amount": 100}]

def test_convert_in_wallet_from_empty_wallet(adding_user, adding_currency):
    user_id = adding_user
    from_currency = adding_currency
    to_currency = "BBB"
    client.post("/add_currency", params={"currency": to_currency, "rate": 4})

    response = client.post("/convert_in_wallet", params={
        "user_id": user_id,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": 100
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Insufficient funds"
    wallet = client.get("/wallet", params={"user_id": user_id}).json()["wallet"]
    assert wallet == []

def test_convert_in_wallet_unknown_user(adding_currency):
    from_currency = adding_currency
    to_currency = "BBB"
    client.post("/add_currency", params={"currency": to_currency, "rate": 4})

    response = client.post("/convert_in_wallet", params={
        "user_id": 99999,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": 100
    })

    assert response.status_code == 404
    assert response.json()["detail"] == "User does not exist"

def test_rates_match_convert():
    # USD rate 1, EUR rate 0.9: 1 USD = 0.9 EUR
    client.post("/add_currency", params={"currency": "USD", "rate": 1})
    client.post("/add_currency", params={"currency": "EUR", "rate": 0.9})

    converted = client.get("/convert", params={"from_currency": "USD", "to_currency": "EUR", "amount": 1}).json()
    rates = client.get("/rates", params={"main_currency": "USD"}).json()["rates"]

    assert converted["converted_amount"] == pytest.approx(0.9)
    # /rates must give the same answer as /convert
    assert rates["USD to EUR"] == pytest.approx(converted["converted_amount"])
