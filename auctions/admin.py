from django.contrib import admin
from auctions.models import Category, Auction, Bid, Comment, Watchlist

# Register your models here.
admin.site.register(Category)
admin.site.register(Auction)
admin.site.register(Bid)
admin.site.register(Comment)
admin.site.register(Watchlist)
