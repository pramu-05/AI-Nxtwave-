import os
import urllib.request
import urllib.error
import uuid

boundary = '----WebKitFormBoundary' + uuid.uuid4().hex
body = []
with open('data/sample.pdf', 'rb') as f:
    data = f.read()
filename = 'sample.pdf'
body.append(('--' + boundary).encode())
body.append(('Content-Disposition: form-data; name="file"; filename="' + filename + '"\r\nContent-Type: application/pdf\r\n\r\n').encode())
body.append(data)
body.append(('--' + boundary + '--\r\n').encode())
payload = b'\r\n'.join(body)
req = urllib.request.Request('http://127.0.0.1:8000/documents/upload', data=payload, headers={'Content-Type': 'multipart/form-data; boundary=' + boundary})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print(r.status)
        print(r.read().decode())
except urllib.error.HTTPError as e:
    print(e.code)
    print(e.read().decode())
