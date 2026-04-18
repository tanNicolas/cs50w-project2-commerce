from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("new-listing", views.new_listing, name="new_listing"),
    path("listing/<int:id>", views.listing_page, name="listing_page"),
    path("listing/<int:id>/add-comment", views.add_comment, name="add_comment"),
    path(
        "listing/<int:id>/add-to-watchlist",
        views.add_to_watchlist,
        name="add_to_watchlist",
    ),
    path(
        "listing/<int:id>/remove-from-watchlist",
        views.remove_from_watchlist,
        name="remove_from_watchlist",
    ),
    path("watchlist", views.watchlist, name="watchlist"),
    path("listing/<int:id>/close-auction", views.close_auction, name="close_auction"),
    path("listing/<int:id>/add-bid", views.add_bid, name="add_bid"),
    path("categories/", views.categories, name="categories"),
    path("categories/<int:id>", views.listings_in_category, name="listings_in_category")
]
