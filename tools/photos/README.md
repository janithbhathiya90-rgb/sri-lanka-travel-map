# Finding free-licensed photos for places

Photos come only from Wikimedia Commons (via Wikidata P18 and Commons geotags), so every one has a free licence and a named author.

1. `grid.py` – Commons geosearch (10 km circles) around places without a photo -> /tmp/ph/grid.json
2. `pick.py` – match file titles / Wikidata labels to place names (all distinctive name words + same kind of place, close by) -> candidates
3. `fetch.py` – read author + licence (extmetadata) and download 500 px thumbnails
4. `sheet.py` – contact sheet to check every photo by eye before it goes in places.json

Wikimedia rate-limits this kind of traffic hard: keep requests a few seconds apart and honour Retry-After.
Image file names are the first 12 hex chars of md5(Commons file name with underscores).
