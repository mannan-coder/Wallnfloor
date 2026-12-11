import re
with open('index.html', 'rb') as f:
    content = f.read().replace(b'\x00', b'').decode('utf-8', errors='ignore')
print("CSS Links:", re.findall(r'<link[^>]*href=[\'"]([^\'"]*)[\'"]', content))
print("Scripts:", re.findall(r'<script[^>]*src=[\'"]([^\'"]*)[\'"]', content))
