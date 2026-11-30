import math
from dataclasses import dataclass
from itertools import count

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto


@dataclass
class Warehouse:
    id: int
    name: str
    capacity: float
    inventory: Varasto


warehouse_pages = Blueprint("warehouse_pages", __name__)


def create_app():
    flask_app = Flask(__name__)
    flask_app.extensions["warehouses"] = []
    flask_app.extensions["warehouse_ids"] = count(1)
    flask_app.register_blueprint(warehouse_pages)
    return flask_app


@warehouse_pages.get("/")
def index():
    warehouses = _warehouses()
    return render_template(
        "index.html",
        warehouses=warehouses,
        total_capacity=sum(warehouse.capacity for warehouse in warehouses),
        total_stock=sum(
            warehouse.inventory.saldo for warehouse in warehouses
        ),
        notice=request.args.get("notice"),
        is_error=request.args.get("error") == "1",
    )


@warehouse_pages.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _positive_number(request.form.get("capacity", ""))
    error = _create_warehouse(name, capacity)
    if error:
        return _redirect_with_notice(error, error=True)
    return _redirect_with_notice(f"{name} was created.")


@warehouse_pages.post("/warehouses/<int:warehouse_id>/items/<action>")
def update_items(warehouse_id, action):
    if action not in ("add", "remove"):
        abort(404)

    warehouse = _find_warehouse(warehouse_id)
    amount = _positive_number(request.form.get("amount", ""))
    if amount is None:
        return _redirect_with_notice(
            "Enter an amount greater than zero.",
            error=True,
        )

    return _redirect_with_notice(_change_stock(warehouse, action, amount))


def _warehouses():
    return current_app.extensions["warehouses"]


def _create_warehouse(name, capacity):
    if not name or capacity is None:
        return "Enter a warehouse name and a size greater than zero."
    if any(item.name.casefold() == name.casefold() for item in _warehouses()):
        return "A warehouse with that name already exists."

    warehouse = Warehouse(
        id=next(current_app.extensions["warehouse_ids"]),
        name=name,
        capacity=capacity,
        inventory=Varasto(capacity),
    )
    _warehouses().append(warehouse)
    return None


def _find_warehouse(warehouse_id):
    warehouse = next(
        (item for item in _warehouses() if item.id == warehouse_id),
        None,
    )
    if warehouse is None:
        abort(404)
    return warehouse


def _change_stock(warehouse, action, amount):
    if action == "add":
        previous_saldo = warehouse.inventory.saldo
        warehouse.inventory.lisaa_varastoon(amount)
        changed = warehouse.inventory.saldo - previous_saldo
        if changed == 0:
            return f"{warehouse.name} is full; nothing was added."
        return f"Added {changed:g} to {warehouse.name}."

    removed = warehouse.inventory.ota_varastosta(amount)
    if removed == 0:
        return f"{warehouse.name} is empty; nothing was removed."
    return f"Removed {removed:g} from {warehouse.name}."


def _positive_number(value):
    try:
        number = float(value)
    except ValueError:
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return number


def _redirect_with_notice(message, error=False):
    return redirect(
        url_for(
            "warehouse_pages.index",
            notice=message,
            error="1" if error else None,
        )
    )


app = create_app()


if __name__ == "__main__":
    app.run()
