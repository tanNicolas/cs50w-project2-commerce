from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect, HttpRequest
from django.shortcuts import render
from django.urls import reverse
from django import forms

from .models import User, Category, Listing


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
    listing = form.save(commit=False)
    listing.user = request.user
    listing.save()
    return HttpResponseRedirect(reverse("index"))


@login_required(login_url="login")
def listing(request: HttpRequest, id: int):
    listing = Listing.objects.get(pk=id)
    return render(request, "auctions/listing.html", {"listing": listing})
