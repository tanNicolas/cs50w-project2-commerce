from decimal import Decimal

from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Count
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Bid, Category, Comment, Listing, User, Watchlist


class NewListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            "title",
            "description",
            "starting_bid",
            "url_image",
            "category",
        ]


class AddCommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        labels = {
            "content": ""  # To not show the "content" label in the comment text input
        }


class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ["bid_price"]
        labels = {"bid_price": "Bid"}


def index(request: HttpRequest):
    listings = Listing.objects.filter(is_active=True).order_by("-created_at")
    return render(
        request,
        "auctions/index.html",
        {
            "listings": listings,
        },
    )


def login_view(request: HttpRequest):
    if request.method == "POST":
        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(
                request,
                "auctions/login.html",
                {"message": "Invalid username and/or password."},
            )
    else:
        return render(request, "auctions/login.html")


def logout_view(request: HttpRequest):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request: HttpRequest):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(
                request, "auctions/register.html", {"message": "Passwords must match."}
            )

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(
                request,
                "auctions/register.html",
                {"message": "Username already taken."},
            )
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")


@login_required(login_url="login")
def new_listing(request: HttpRequest):
    if request.method == "POST":
        form = NewListingForm(request.POST)
        if not form.is_valid():
            return render(request, "auctions/new-listing.html", {"form": form})
        added_listing = Listing.objects.create(user=request.user, **form.cleaned_data)
        # Since category is optional, if it's not provided enforce a blank_category
        if not added_listing.category:
            blank_category = Category.objects.filter(name="No Category").first()
            if not blank_category:
                blank_category = Category.objects.create(name="No Category")
            added_listing.category = blank_category
            added_listing.save()
        messages.add_message(request, messages.SUCCESS, "Auction listed successfully")
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/new-listing.html", {"form": NewListingForm()})


def listing_page(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    comment_form = AddCommentForm()
    comments = Comment.objects.filter(listing=listing).order_by("created_at")
    all_bids = Bid.objects.filter(listing=listing)

    listing_in_watchlist = False
    if request.user.is_authenticated:
        listing_in_watchlist = Watchlist.objects.filter(
            user=request.user,
        ).filter(
            listing=listing,
        )

    return render(
        request,
        "auctions/listing-page.html",
        {
            "listing": listing,
            "form": comment_form,
            "comments": comments,
            "number_of_bids": len(all_bids),
            "listing_in_watchlist": listing_in_watchlist,
            "bid_form": BidForm(),
        },
    )


@require_POST
def add_comment(request: HttpRequest, id: int):
    # comment_form = AddCommentForm(request.POST)
    listing = Listing.objects.get(pk=id)
    content = request.POST.get("content")
    Comment.objects.create(listing=listing, user=request.user, content=content)
    messages.add_message(
        request, messages.SUCCESS, "Your comment was successfully added"
    )
    return redirect("listing_page", id=id)


@require_POST
def add_to_watchlist(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    Watchlist.objects.create(listing=listing, user=request.user)
    return redirect("listing_page", id=id)


@require_POST
def remove_from_watchlist(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    Watchlist.objects.filter(user=request.user, listing=listing).delete()
    return redirect("listing_page", id=id)


@login_required(login_url="login")
def watchlist(request: HttpRequest):
    listings = Watchlist.objects.filter(user=request.user)
    return render(
        request,
        "auctions/watchlist.html",
        {
            "listings_in_watchlist": listings,
        },
    )


@login_required(login_url="login")
def close_auction(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    listing.is_active = False
    listing.save()
    return redirect("listing_page", id=id)


@require_POST
@login_required(login_url="login")
def add_bid(request: HttpRequest, id: int):
    bid_form = BidForm(request.POST)
    if not bid_form.is_valid():
        return HttpResponse(bid_form.errors.as_json())
    bid_price = request.POST["bid_price"]
    bid_price = Decimal(bid_price)
    listing = Listing.objects.get(pk=id)
    if listing.winning_bid:
        # Bid has to be greater than the winning bid
        if not (bid_price > listing.winning_bid.bid_price):
            messages.add_message(
                request,
                messages.ERROR,
                f"As there are bids already placed yours have to be higher than \
                    ${listing.winning_bid.bid_price}",
            )
            return redirect("listing_page", id=id)
    else:
        # If no bids then it has to be greater or equal than starting bid
        if not (bid_price >= listing.starting_bid):
            messages.add_message(
                request,
                messages.ERROR,
                f"As there are no bids placed yours have to be equal or higher \
                    than ${listing.starting_bid}",
            )
            return redirect("listing_page", id=id)
    inserted_bid = Bid.objects.create(
        user=request.user, listing=listing, bid_price=bid_price
    )
    listing.winning_bid = inserted_bid
    listing.save()
    messages.add_message(
        request,
        messages.SUCCESS,
        "Bid successfully placed! You are now leading the auction!",
    )
    return redirect("listing_page", id=id)


def categories(request: HttpRequest):
    listings_by_category = (
        Listing.objects.values("category__id", "category__name")
        .filter(is_active=True)
        .annotate(total=Count("id"))
    )
    category_groups = [
        {
            "category_name": d["category__name"],
            "total": d["total"],
            "id": d["category__id"],
        }
        for d in listings_by_category
    ]
    category_groups.sort(key=lambda x: x["category_name"])
    return render(request, "auctions/categories.html", {"categories": category_groups})


def listings_in_category(request: HttpRequest, id: int):
    category = Category.objects.get(pk=id)
    listings = Listing.objects.filter(category=category).filter(is_active=True)
    return render(
        request,
        "auctions/index.html",
        {"listings": listings, "category_name": category.name},
    )
