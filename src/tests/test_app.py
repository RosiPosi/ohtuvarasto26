from app import create_app


def test_index_shows_empty_warehouse_list():
    client = create_app().test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"No warehouses yet" in response.data
    assert b"TOTAL CAPACITY" in response.data


def test_create_warehouse_and_add_stock_up_to_capacity():
    client = create_app().test_client()

    response = client.post(
        "/warehouses",
        data={"name": "North storage", "capacity": "10"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"North storage" in response.data

    response = client.post(
        "/warehouses/1/items/add",
        data={"amount": "12"},
        follow_redirects=True,
    )

    assert b"Added 10 to North storage." in response.data
    assert b"10.0 <span>/ 10.0" in response.data
    assert b"100% full" in response.data


def test_remove_stock_does_not_make_saldo_negative():
    client = create_app().test_client()
    client.post("/warehouses", data={"name": "Cold room", "capacity": "8"})
    client.post("/warehouses/1/items/add", data={"amount": "3"})

    response = client.post(
        "/warehouses/1/items/remove",
        data={"amount": "5"},
        follow_redirects=True,
    )

    assert b"Removed 3 from Cold room." in response.data
    assert b"0.0 <span>/ 8.0" in response.data


def test_invalid_warehouse_and_item_inputs_show_errors():
    client = create_app().test_client()

    response = client.post(
        "/warehouses",
        data={"name": "Invalid", "capacity": "-1"},
        follow_redirects=True,
    )
    assert (
        b"Enter a warehouse name and a size greater than zero."
        in response.data
    )

    client.post("/warehouses", data={"name": "Dry goods", "capacity": "10"})
    response = client.post(
        "/warehouses/1/items/add",
        data={"amount": "nan"},
        follow_redirects=True,
    )
    assert b"Enter an amount greater than zero." in response.data
