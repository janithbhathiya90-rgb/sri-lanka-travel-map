"""Hotel prices and links through Stay22 (affiliate), chosen by Janith on 2027-01-01. Partner ID AID, script ID LMA (Stay22 Hub > Script Builder).
Three parts, all on through this file and assets/stay22.js:
1. map_box(): Stay22's map with live hotel prices, on the "Where to stay" pages, the town guides and the full page of each stay.
2. for_route(), for_weekend(), for_place() and for_stay(): links to a hotel search for a town or a place, or to one stay by name.
3. use_script(): the pages that load Stay22's own script, which adds hotel links to the text and turns links to booking sites into affiliate links."""
import datetime as dt
from html import escape as e
from urllib.parse import urlencode
AID, LMA = "jbholdings", "6b37b873ad340f03bb81cf3e"

def hotels(campaign, **where):
    """A hotel search. where = address="Ella, Sri Lanka", or lat= and lng=."""
    return "https://www.stay22.com/allez/roam?" + urlencode({"aid": AID, **where, "campaign": campaign})
def map_url(lat, lng, campaign, zoom=14):
    return "https://www.stay22.com/embed/gm?" + urlencode({"aid": AID, "lat": lat, "lng": lng, "zoom": zoom, "maincolor": "f3bc44", "ljs": "en", "unitsystem": "metric", "scroll": "disabled", "campaign": campaign})
def attrs(url, where):
    return (f'href="{e(url)}" rel="sponsored nofollow noopener" target="_blank" '
            f"""onclick="window.dataLayer&amp;&amp;dataLayer.push({{event:'hotel_click',hotel_where:'{where}',page:location.pathname}})\"""")
def note(up): return f'<p class="affnote">Affiliate links through Stay22: if you book, we may earn a commission, at no extra cost to you. <a href="{up}terms.html#hotels">How this works</a></p>'

def map_box(town, lat, lng, campaign, up="../", tag="h2", heading=None, address=None):
    """The map itself is put in by assets/stay22.js when the visitor gets near it, or after a tap in Europe. Without JavaScript the button is a normal link."""
    heading = heading or f"Hotel prices in {town} on a map"; address = address or f"{town}, Sri Lanka"
    return (f'<section class="tourbox hotelbox" id="hotel-prices"><{tag}>{e(heading)}</{tag}>{note(up)}'
            f'<div class="s22map" data-src="{e(map_url(lat, lng, campaign))}" data-title="{e(heading)}"><a class="tgo" {attrs(hotels(campaign, address=address), "map")}>Show Hotel Prices</a></div>'
            f'<p class="affnote">Prices come from booking sites such as Booking.com and Vrbo and change all the time. Pick your dates on the map to see the price for your stay.</p></section>')

def for_route(r, nights):
    """One hotel link for each place you sleep. nights = route_pages.nights(r)."""
    camp = f'route-{r["slug"]}'[:60]; seen = {}
    for b, x, y, _ in nights: seen.setdefault(b, []).append(f"Night {x}" if x == y else f"Nights {x} to {y}")
    row = lambda b, n: f'<li><a class="tour" {attrs(hotels(camp, address=f"{b}, Sri Lanka"), "route")}><span class="tx"><b>Hotels in {e(b)}</b><small>{e(", ".join(n))}</small></span><span class="tgo">See Prices</span></a></li>'
    return f'<section class="tourbox hotelbox" id="hotels"><h2>Hotels for this route</h2>{note("../")}<ul class="tours n1">{"".join(row(b, n) for b, n in seen.items())}</ul></section>'

def for_weekend(stays, start, slug, extra=""):
    """Hotel buttons for one trip of a long weekend, with the dates filled in. extra = tour links to show beside them. stays = [(place, lat, lng, nights)], start = the first day.
    assets/planner.js takes the dates out of the link once they have passed."""
    out, d = "", start
    for name, lat, lng, n in stays:
        to = d + dt.timedelta(n)
        when = f"{d.day} to {to.day} {to:%B}" if d.month == to.month else f"{d.day} {d:%B} to {to.day} {to:%B}"
        url = hotels(f"weekend-{slug}"[:60], lat=lat, lng=lng, checkin=d.isoformat(), checkout=to.isoformat())
        out += f'<a class="tour hoteltile" data-in="{d.isoformat()}" {attrs(url, "weekend")}><span class="tx"><b>Hotels in {e(name)}</b><small>{when}, {n} night{"s" if n > 1 else ""}</small></span><span class="tgo">See Prices</span></a>'
        d = to
    return f'<div class="wkbook">{out}{extra}</div>'

def for_place(p, campaign):
    """A button for the "Stays nearby" part of a place page."""
    return f'<a class="btn hprice" {attrs(hotels(campaign, lat=round(p["lat"], 4), lng=round(p["lon"], 4)), "place")}>Check hotel prices</a>'

OFF = {"404.html", "privacy.html", "terms.html", "community.html", "stays/owner.html"}
def use_script(path):
    """Every page but the home page (its own file, Janith's choice) and the legal pages. Also not on stay/ and the owner form, like Hotjar:
    people type their name and email address there. Pages in stay/ still load stay22.js for the map, without the script ID."""
    return path not in OFF and not path.startswith("stay/")

def for_stay(name, town, slug):
    """The "Check prices" button on the page of one stay: looks the stay up by name. assets/stay-details.js builds the same link."""
    url = hotels(f"stay-{slug}"[:60], hotelname=name, address=f"{town}, Sri Lanka")
    return f'<a class="btn hprice" {attrs(url, "stay")} data-go="prices">Check prices</a>'
STAY_NOTE = '<p class="small">Check prices searches for this stay on booking sites through Stay22. It is an affiliate link: if you book, we may earn a commission, at no extra cost to you. Small stays are not always on those sites, so look at the name before you book, or contact the stay directly.</p>'
