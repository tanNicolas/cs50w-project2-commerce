# CS50W Project 2 — Commerce

An eBay-like auction site built with Django and Bootstrap 4 as part of
[CS50's Web Programming with Python and JavaScript](https://cs50.harvard.edu/web/).
Users can post auction listings, place bids, comment on listings, and keep a
watchlist of the auctions they care about.  
You can visit a hosted version on AWS Lightsail [here](https://django-commerce.0h9rah8ctatb4.sa-east-1.cs.amazonlightsail.com/).

> **Specification:** <https://cs50.harvard.edu/web/projects/2/commerce/>

## Demo

A video is **required** by the course

[![Project2](https://img.youtube.com/vi/Piib_DCOZ_w/0.jpg)](https://www.youtube.com/watch?v=Piib_DCOZ_w)

## Features

- **Active listings** (`/`) — every open auction with photo, description and
  current price (highest bid, or the starting bid if nobody has bid yet).
- **Auth** — register, log in, log out; Django sessions and password hashing.
- **Create listing** (`/new-listing`) — title, description, starting bid, plus
  an optional image URL and category. Listings without one go to `No Category`.
- **Listing page** (`/listing/<id>`) — details, current/closing price, comments,
  the bid form and the watchlist button.
- **Bidding** — must be ≥ the starting bid and greater than the current highest
  bid; otherwise an error is shown. You can't bid on your own listing or on a
  closed auction.
- **Watchlist** — add/remove listings, with a badge in the navbar and a
  dedicated page listing them all. You can't watchlist your own listings.
- **Comments** — signed-in users can comment; empty comments are rejected and
  comments are shown chronologically.
- **Close auction** — only the publisher can close their listing, making the
  highest bidder the winner; the page then says who won.
- **Categories** (`/categories/`) — all categories with the count of active
  listings; clicking one shows only those listings.
- **Django admin** (`/admin/`) — listings, bids, comments, categories and
  watchlists are all manageable.

## Routes

| URL                                   | Method   | Purpose                                 |
| ------------------------------------- | -------- | --------------------------------------- |
| `/`                                   | GET      | All active listings                     |
| `/login` · `/logout` · `/register`    | GET/POST | Authentication                          |
| `/new-listing`                        | GET/POST | Create a listing (login required)       |
| `/listing/<id>`                       | GET      | Listing details, comments, bid form     |
| `/listing/<id>/add-bid`               | POST     | Place a bid (login required)            |
| `/listing/<id>/add-comment`           | POST     | Add a comment (login required)          |
| `/listing/<id>/add-to-watchlist`      | POST     | Add to watchlist (login required)       |
| `/listing/<id>/remove-from-watchlist` | POST     | Remove from watchlist (login required)  |
| `/listing/<id>/close-auction`         | POST     | Close your own auction (publisher only) |
| `/watchlist`                          | GET      | Your watchlist (login required)         |
| `/categories/` · `/categories/<id>`   | GET      | All categories, and one category        |

## Files

| Path                                  | Purpose                                                          |
| ------------------------------------- | ---------------------------------------------------------------- |
| `commerce/`                           | Project settings, root URLs, WSGI/ASGI entry points              |
| `auctions/models.py`                  | `User`, `Listing`, `Bid`, `Comment`, `Category`, `Watchlist`     |
| `auctions/views.py`                   | Views for every route, forms and bid validation                  |
| `auctions/urls.py`                    | URL configuration of the `auctions` app                          |
| `auctions/admin.py`                   | Django admin registration for every model                        |
| `auctions/context_processors.py`      | Watchlist counter in the navbar                                  |
| `auctions/templates/auctions/`        | `layout.html` plus one template per page                         |
| `auctions/static/auctions/`           | `styles.css`, `favicon.png`, `no-image.png`, `project_slide.svg` |
| `auctions/tests.py`                   | Test stub — no automated tests yet                               |
| `Dockerfile`                          | Production image: migrate + gunicorn on port 8000                |
| `requirements.txt` / `pyproject.toml` | Dependencies (Django, gunicorn, whitenoise, python-dotenv)       |
| `db.sqlite3`                          | SQLite database (created by `migrate`)                           |

## Usage

The project is a standard Django app. Clone it and install the dependencies.

With [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py collectstatic --noinput
uv run python manage.py runserver
```

Or with a virtualenv:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

Or with Docker:

```bash
docker build -t django-commerce .
docker run --env-file .env -p 8000:8000 django-commerce
```

`DJANGO_SECRET_KEY` is read from `.env`:

```bash
DJANGO_SECRET_KEY=change-me
```

The app falls back to `placeholder` if it is unset. Create an admin account with
`python manage.py createsuperuser` (for Docker, run it inside the container).

Because `DEBUG` is `False`, run `collectstatic` once before `runserver` so
WhiteNoise can serve the stylesheet and images.

Then visit <http://localhost:8000>.

## Specification checklist

Per the [official spec](https://cs50.harvard.edu/web/projects/2/commerce/):

- [x] **Models** — `Listing`, `Bid` and `Comment` in addition to `User`, plus
      optional `Category` and `Watchlist` models.
- [x] **Create Listing** — title, description, starting bid, optional image URL
      and optional category.
- [x] **Active Listings Page** — default route lists every active auction with
      title, description, current price and photo.
- [x] **Listing Page** — all details, current price, comments, bid form and
      watchlist button.
- [x] **Bidding** — must be ≥ the starting bid and > any other bid; errors are
      shown otherwise, and you can't bid on your own listing.
- [x] **Closing an auction** — the publisher can close it, making the highest
      bidder the winner; the winner is told they won.
- [x] **Watchlist** — add/remove listings, with a page listing them all.
- [x] **Comments** — signed-in users can comment; all comments are displayed.
- [x] **Categories** — a page of all categories linking to their active listings.
- [x] **Django Admin** — admins can view, add, edit and delete listings,
      comments and bids.
- [x] **Aesthetics** — Bootstrap 4 plus a small custom stylesheet, shared layout.
