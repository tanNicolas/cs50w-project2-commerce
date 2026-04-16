from django.http import HttpRequest
from auctions.models import Watchlist

# To show a badged number of Auctions in the user's watchlist up in the navbar
def watchlist_len(request: HttpRequest):
    if not request.user.is_authenticated:
        return {
            "watchlist_len": 0
        }
    user_wachlist = Watchlist.objects.filter(user=request.user)
    return {
        "watchlist_len": len(user_wachlist)
    }


