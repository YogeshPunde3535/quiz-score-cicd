"""Run with Python 3 against either local deployment."""
import json
from urllib.request import urlopen
from urllib.error import HTTPError

def get(path):
    with urlopen("http://127.0.0.1:8080" + path, timeout=5) as response:
        return json.load(response)

print(get("/"))
assert get("/health")["status"] == "ok"
for correct, total, expected in [(8,10,80), (1,3,33.33), (0,5,0), (5,5,100)]:
    assert get(f"/score?correct={correct}&total={total}")["percentage"] == expected
for query, status in [("correct=6&total=5",400), ("correct=0&total=0",400),
                      ("correct=-1&total=5",400), ("correct=x&total=5",422)]:
    try:
        get("/score?" + query)
    except HTTPError as error:
        assert error.code == status
    else:
        raise AssertionError(query)
print("Health and all eight score checks passed.")
