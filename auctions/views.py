from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, HttpRequest
from django.shortcuts import render, redirect
from django.urls import reverse
from django import forms

from .models import User, Category, Listing, Comment, Bid, Watchlist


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
            "content": ""
        }  # To not show the "content" label in the comment text input


def index(request: HttpRequest):
    listings = Listing.objects.filter(is_active=True).order_by("-created_at")
    return render(
        request,
        "auctions/index.html",
        {"listings": listings},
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
    if request.method == "GET":
        return render(request, "auctions/new-listing.html", {"form": NewListingForm()})
    form = NewListingForm(request.POST)
    if not form.is_valid():
        return render(request, "auctions/new-listing.html", {"form": form})
    # Add user manually
    Listing.objects.create(user=request.user, **form.cleaned_data)
    return HttpResponseRedirect(reverse("index"))


def listing_page(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    comment_form = AddCommentForm()
    comments = Comment.objects.filter(listing=listing).order_by("created_at")
    all_bids = Bid.objects.filter(listing=listing)
    if request.user.is_authenticated:
        listing_in_watchlist = Watchlist.objects.filter(
            user=request.user,
        ).filter(
            listing=listing,
        )
    else:
        listing_in_watchlist = False
    return render(
        request,
        "auctions/listing-page.html",
        {
            "listing": listing,
            "form": comment_form,
            "comments": comments,
            "bids": all_bids,
            "number_of_bids": len(all_bids),
            "listing_in_watchlist": listing_in_watchlist,
        },
    )


@require_POST
def add_comment(request: HttpRequest, id: int):
    comment_form = AddCommentForm(request.POST)
    listing = Listing.objects.get(pk=id)
    content = request.POST.get("content")
    Comment.objects.create(listing=listing, user=request.user, content=content)
    return redirect("listing_page", id=id)
