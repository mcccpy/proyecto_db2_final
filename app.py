import logging
import os
import re
import uuid
from pathlib import Path

from bson import ObjectId
from bson.errors import InvalidId
from flask import Flask, abort, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from database import dbConnection
from product import Product


logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "local-development-key")
app.config["UPLOAD_FOLDER"] = Path(app.root_path) / "static" / "uploads"
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

COLLECTION_NAME = "products"
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
DEFAULT_IMAGE = "/static/img/default-car.svg"


def get_products_collection():
    database = dbConnection()
    if database is None:
        abort(503)
    return database[COLLECTION_NAME]


def product_or_404(product_id):
    try:
        object_id = ObjectId(product_id)
    except (InvalidId, TypeError):
        abort(404)
    product = get_products_collection().find_one({"_id": object_id})
    if product is None:
        abort(404)
    return product


def get_categories(collection):
    return sorted(category for category in collection.distinct("category") if category)


def validate_product_form(form):
    values = {
        "name": form.get("name", "").strip(),
        "category": form.get("category", "").strip(),
        "description": form.get("description", "").strip(),
        "price": form.get("price", "").strip(),
        "stock": form.get("stock", "").strip(),
        "discount": form.get("discount", "0").strip() or "0",
        "image_url": form.get("image_url", "").strip(),
    }
    errors = []

    if not values["name"]:
        errors.append("El nombre es obligatorio.")
    if not values["category"]:
        errors.append("La categoría es obligatoria.")

    try:
        price = float(values["price"])
        if price < 0:
            raise ValueError
    except (TypeError, ValueError):
        price = None
        errors.append("El precio debe ser un número mayor o igual que cero.")

    try:
        stock = int(values["stock"])
        if stock < 0:
            raise ValueError
    except (TypeError, ValueError):
        stock = None
        errors.append("El stock debe ser un entero mayor o igual que cero.")

    try:
        discount = int(values["discount"])
        if not 0 <= discount <= 90:
            raise ValueError
    except (TypeError, ValueError):
        discount = None
        errors.append("El descuento debe ser un entero entre 0 y 90.")

    if price is not None and not (float("-inf") < price < float("inf")):
        price = None
        errors.append("El precio debe ser un número válido.")

    return values, price, stock, discount, errors


def save_product_image(upload):
    if upload is None or not upload.filename:
        return None

    safe_name = secure_filename(upload.filename)
    extension = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("El archivo debe ser una imagen PNG, JPG, JPEG, WEBP o GIF.")

    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)
    filename = "{}.{}".format(uuid.uuid4().hex, extension)
    upload.save(app.config["UPLOAD_FOLDER"] / filename)
    return url_for("static", filename="uploads/" + filename)


def product_form_context(product=None, form_data=None):
    return {
        "product": product or {},
        "form_data": form_data or {},
        "is_edit": product is not None,
    }


def render_product_form(product=None, form_data=None, status=200):
    return render_template("product_form.html", **product_form_context(product, form_data)), status


def store_product(product_id=None):
    values, price, stock, discount, errors = validate_product_form(request.form)
    collection = get_products_collection()
    existing = product_or_404(product_id) if product_id else None
    if errors:
        for error in errors:
            flash(error, "error")
        return render_product_form(existing, values)

    upload = request.files.get("image_file")
    if upload and upload.filename:
        try:
            image = save_product_image(upload)
        except ValueError as error:
            flash(str(error), "error")
            return render_product_form(existing, values)
    else:
        image = None
    image = image or values["image_url"]
    if not image:
        image = (existing or {}).get("image") or DEFAULT_IMAGE

    vehicle = Product(
        name=values["name"],
        description=values["description"],
        price=price,
        stock=stock,
        category=values["category"],
        image=image,
        discount=discount,
    ).toDBCollection()

    if existing is None:
        collection.insert_one(vehicle)
        flash("El auto se agregó al stock.", "success")
        return redirect(url_for("product_list"))

    collection.update_one({"_id": existing["_id"]}, {"$set": vehicle})
    flash("Los datos del auto se actualizaron.", "success")
    return redirect(url_for("product_detail", product_id=str(existing["_id"])))


@app.route("/")
def index():
    collection = get_products_collection()
    latest_products = list(collection.find().sort("_id", -1).limit(6))
    offers = list(collection.find({"discount": {"$gt": 0}}).sort("_id", -1).limit(3))
    return render_template("index.html", latest_products=latest_products, offers=offers)


@app.route("/products")
def product_list():
    collection = get_products_collection()
    filters = {
        "q": request.args.get("q", "").strip(),
        "category": request.args.get("category", "").strip(),
        "min_price": request.args.get("min_price", "").strip(),
        "max_price": request.args.get("max_price", "").strip(),
        "offers": request.args.get("offers") == "1",
    }
    query = {}
    if filters["q"]:
        query["name"] = {"$regex": re.escape(filters["q"]), "$options": "i"}
    if filters["category"]:
        query["category"] = filters["category"]
    price_range = {}
    for key, operator in (("min_price", "$gte"), ("max_price", "$lte")):
        if filters[key]:
            try:
                price_range[operator] = float(filters[key])
            except ValueError:
                flash("El precio del filtro debe ser un número válido.", "error")
    if price_range:
        query["price"] = price_range
    if filters["offers"]:
        query["discount"] = {"$gt": 0}

    products = list(collection.find(query).sort("_id", -1))
    return render_template(
        "product_list.html",
        products=products,
        categories=get_categories(collection),
        filters=filters,
    )


@app.route("/products/new", methods=["GET", "POST"])
def product_new():
    if request.method == "POST":
        return store_product()
    return render_product_form()


@app.route("/products/<product_id>")
def product_detail(product_id):
    product = product_or_404(product_id)
    return render_template("product_detail.html", product=product)


@app.route("/products/<product_id>/edit", methods=["GET", "POST"])
def product_edit(product_id):
    product = product_or_404(product_id)
    if request.method == "POST":
        return store_product(product_id)
    return render_product_form(product)


@app.route("/products/<product_id>/delete", methods=["GET", "POST"])
def product_delete(product_id):
    product = product_or_404(product_id)
    if request.method == "POST":
        get_products_collection().delete_one({"_id": product["_id"]})
        flash("El auto se eliminó del stock.", "success")
        return redirect(url_for("product_list"))
    return render_template("product_delete.html", product=product)


@app.errorhandler(404)
def page_not_found(_error):
    return render_template("error.html", code=404), 404


@app.errorhandler(503)
def database_unavailable(_error):
    return render_template("error.html", code=503), 503


@app.errorhandler(413)
def upload_too_large(_error):
    flash("La imagen supera el tamaño máximo de 8 MB.", "error")
    return render_template("error.html", code=413), 413


if __name__ == "__main__":
    app.run(port=4000, debug=True)
