import json
import os
import string
import random
from flask import Flask, request, redirect, jsonify

# small url shortener with flask. it saves the links in a json file.
# pip install flask, then: python app.py

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "links.json")


def load():
    # read the saved links, empty dict if no file yet
    if not os.path.exists(DB):
        return {}
    with open(DB) as f:
        return json.load(f)


def save(links):
    with open(DB, "w") as f:
        json.dump(links, f, indent=2)


def make_code(n=6):
    # random short code like "a8Kf2x"
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(n))


@app.route("/shorten", methods=["POST"])
def shorten():
    # i send json like {"url": "https://..."} and get a code back
    url = request.json.get("url")
    if not url:
        return jsonify({"error": "need a url"}), 400

    links = load()
    code = make_code()
    while code in links:  # make sure i dont reuse a code
        code = make_code()
    links[code] = url
    save(links)
    return jsonify({"code": code, "short": request.host_url + code})


@app.route("/<code>")
def go(code):
    # look up the code and redirect to the real url
    links = load()
    if code in links:
        return redirect(links[code])
    return "not found", 404


if __name__ == "__main__":
    app.run(debug=True)
