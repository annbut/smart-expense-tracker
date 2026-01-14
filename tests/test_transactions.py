def test_create_and_list_transactions(client):
    r = client.post("/transactions", json={
        "description": "Coffee",
        "amount": 4.5,
        "category": "food",
    })
    assert r.status_code == 201, r.text
    created = r.json()
    assert created["description"] == "Coffee"
    assert created["amount"] == 4.5
    assert created["category"] == "food"
    assert "id" in created

    r2 = client.get("/transactions")
    assert r2.status_code == 200, r2.text
    items = r2.json()
    assert len(items) >= 1


def test_update_transaction(client):
    r = client.post("/transactions", json={
        "description": "Metro",
        "amount": 2.0,
        "category": "transport",
    })
    tx_id = r.json()["id"]

    upd = client.patch(f"/transactions/{tx_id}", json={"amount": 2.5, "description": "Metro ticket"})
    assert upd.status_code == 200, upd.text
    data = upd.json()
    assert data["amount"] == 2.5
    assert data["description"] == "Metro ticket"


def test_summary(client):
    # добавим пару транзакций
    client.post("/transactions", json={"description": "A", "amount": 10, "category": "food"})
    client.post("/transactions", json={"description": "B", "amount": 5, "category": "transport"})

    r = client.get("/transactions/summary")
    assert r.status_code == 200, r.text
    payload = r.json()

    assert "total_amount" in payload
    assert payload["total_amount"] >= 15

    cats = {x["category"]: x["total_amount"] for x in payload["by_category"]}
    assert "food" in cats
    assert "transport" in cats
