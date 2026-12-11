import urllib.request
import os

os.makedirs('assets', exist_ok=True)
url = "https://actions.google.com/sounds/v1/water/rain_on_roof.ogg"
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response, open("assets/music.ogg", 'wb') as out_file:
        out_file.write(response.read())
    print("Downloaded music.ogg successfully.")
except Exception as e:
    print(f"Failed to download: {e}")
