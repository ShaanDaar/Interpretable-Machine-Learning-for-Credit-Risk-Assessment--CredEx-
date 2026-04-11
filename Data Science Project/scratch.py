import urllib.request, urllib.error
import json
data = json.dumps({'email': 'test5@test.com', 'password': 'pass', 'name': 'Test', 'company': 'TestCo'}).encode()
req = urllib.request.Request('http://127.0.0.1:8000/api/auth/register', data=data, headers={'Content-Type': 'application/json'})
try:
    urllib.request.urlopen(req)
    print("Success")
except urllib.error.HTTPError as e:
    print(e.read().decode())
