import urllib.request
import os

assets_js = 'f:/Wallnfloor/project/assets/js'
os.makedirs(assets_js, exist_ok=True)

react_url = 'https://unpkg.com/react@18/umd/react.production.min.js'
react_dom_url = 'https://unpkg.com/react-dom@18/umd/react-dom.production.min.js'

urllib.request.urlretrieve(react_url, os.path.join(assets_js, 'react.production.min.js'))
urllib.request.urlretrieve(react_dom_url, os.path.join(assets_js, 'react-dom.production.min.js'))

print("Downloaded local React and ReactDOM files!")
