import sqlite3
import urllib.request
import urllib.error
import urllib.parse
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "my_secret_key"

USERNAME = "admin"
PASSWORD = "password"

API_KEY = "PASTE_YOUR_REAL_API_KEY_HERE"


def get_db_connection():
    conn = sqlite3.connect("books.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn TEXT,
            title TEXT,
            author TEXT,
            page_count INTEGER,
            average_rating REAL
        )
    """)

    columns = conn.execute("PRAGMA table_info(books)").fetchall()
    column_names = [column["name"] for column in columns]

    if "thumbnail_url" not in column_names:
        conn.execute("ALTER TABLE books ADD COLUMN thumbnail_url TEXT")

    conn.commit()
    conn.close()


def save_book_from_google(url, fallback_value):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    response = urllib.request.urlopen(req, timeout=10)
    data = json.loads(response.read().decode("utf-8"))

    if "items" not in data or len(data["items"]) == 0:
        return "No book found."

    book_info = data["items"][0].get("volumeInfo", {})

    title = book_info.get("title", "N/A")
    authors = ", ".join(book_info.get("authors", ["N/A"]))
    page_count = book_info.get("pageCount", 0)
    average_rating = book_info.get("averageRating", 0)

    image_links = book_info.get("imageLinks", {})
    thumbnail_url = image_links.get("thumbnail") or image_links.get("smallThumbnail") or ""

    if thumbnail_url.startswith("http://"):
        thumbnail_url = thumbnail_url.replace("http://", "https://", 1)

    isbn_value = fallback_value
    identifiers = book_info.get("industryIdentifiers", [])

    for item in identifiers:
        if item.get("type") == "ISBN_13":
            isbn_value = item.get("identifier")
            break
        elif item.get("type") == "ISBN_10" and isbn_value == fallback_value:
            isbn_value = item.get("identifier")

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO books (isbn, title, author, page_count, average_rating, thumbnail_url)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (isbn_value, title, authors, page_count, average_rating, thumbnail_url)
    )
    conn.commit()
    conn.close()

    return "success"


@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == USERNAME and password == PASSWORD:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            flash("Wrong username or password.")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    conn.close()

    return render_template("dashboard.html", books=books)


@app.route("/add_book", methods=["POST"])
def add_book():
    if "user" not in session:
        return redirect(url_for("login"))

    isbn = request.form.get("isbn", "").strip()

    if not isbn:
        flash("Please enter an ISBN.")
        return redirect(url_for("dashboard"))

    if API_KEY == "PASTE_YOUR_REAL_API_KEY_HERE":
        flash("Please add your Google Books API key in app.py first.")
        return redirect(url_for("dashboard"))

    params = urllib.parse.urlencode({
        "q": f"isbn:{isbn}",
        "key": API_KEY
    })
    url = f"https://www.googleapis.com/books/v1/volumes?{params}"

    try:
        result = save_book_from_google(url, isbn)

        if result == "success":
            flash("Book added successfully.")
        else:
            flash(result)

    except urllib.error.HTTPError as e:
        flash(f"HTTP Error {e.code}")
        print("HTTP ERROR:", e)

    except Exception as e:
        flash("Error processing book data.")
        print("REAL ERROR:", e)

    return redirect(url_for("dashboard"))


@app.route("/add_book_by_title", methods=["POST"])
def add_book_by_title():
    if "user" not in session:
        return redirect(url_for("login"))

    title_search = request.form.get("title_search", "").strip()

    if not title_search:
        flash("Please enter a title.")
        return redirect(url_for("dashboard"))

    if API_KEY == "PASTE_YOUR_REAL_API_KEY_HERE":
        flash("Please add your Google Books API key in app.py first.")
        return redirect(url_for("dashboard"))

    params = urllib.parse.urlencode({
        "q": f"intitle:{title_search}",
        "key": API_KEY
    })
    url = f"https://www.googleapis.com/books/v1/volumes?{params}"

    try:
        result = save_book_from_google(url, "Title Search")

        if result == "success":
            flash("Book added from title search successfully.")
        else:
            flash(result)

    except urllib.error.HTTPError as e:
        flash(f"HTTP Error {e.code}")
        print("HTTP ERROR:", e)

    except Exception as e:
        flash("Error processing title search.")
        print("REAL ERROR:", e)

    return redirect(url_for("dashboard"))


@app.route("/delete_book/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()

    flash("Book deleted successfully.")
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)