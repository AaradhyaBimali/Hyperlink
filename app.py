from flask import Flask, jsonify, request, send_file

from main import crawl

app = Flask(__name__)


@app.route("/")
def home():
    return send_file("website.html")


@app.route("/main.py")
def download():
    return send_file("main.py", as_attachment=True)


@app.route("/crawl")
def crawl_site():
    url = request.args.get("url", "")
    if not url.startswith(("http://", "https://")):
        return jsonify(error="Paste a URL starting with http:// or https://"), 400
    return jsonify(crawl(url, request.args.get("method", "bfs")))


if __name__ == "__main__":
    app.run()  # reachable from your own computer only