# BookStore

BookStore is an online bookstore built with Django. Shoppers can filter books by genre, sort the catalog, and read or write reviews. They can update cart quantities, apply discount codes, choose a delivery option, and track orders from their account.

## Screenshots

### Catalog

![Book catalog with genre filters and sorting options](docs/screenshots/catalog.webp)

### Book Details

![Book cover, description, price, and a reader review](docs/screenshots/book-details.webp)

### Cart

![Shopping cart with book quantities and a discount code](docs/screenshots/cart.webp)

### Checkout

![Order review showing the shipping address, delivery method, and total](docs/screenshots/checkout.webp)

### Order History

![Customer orders with dates, statuses, and totals](docs/screenshots/order-history.webp)

## Run Locally

Local setup requires Python 3.11 and uses SQLite.

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY=local-dev-only DEBUG=True
python manage.py migrate
python manage.py loaddata books_data.json
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). To try checkout, run `python manage.py createsuperuser` and add an active shipping method in `/admin/`. You can also upload book covers there.
