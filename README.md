\# IS211 Course Project - Book Catalogue



\## Project Description

This project is a Flask web application that allows a user to manage a personal book catalogue. The user can log in, search for books by ISBN, save books to a SQLite database, view saved books, and delete books from the catalogue.



I also completed extra credit features. The application allows searching by book title and it can save and display thumbnail images for books when available from the Google Books API.



\## Features

\- User login

\- Search for a book by ISBN using the Google Books API

\- Save book information into a SQLite database

\- View saved books in a table

\- Delete books from the catalogue

\- Extra credit: search by title

\- Extra credit: display thumbnail images



\## Technologies Used

\- Python

\- Flask

\- SQLite

\- HTML

\- CSS

\- Google Books API



\## Database Model

The application uses a SQLite database called `books.db`.



The `books` table includes these fields:

\- `id` - primary key

\- `isbn` - book ISBN

\- `title` - title of the book

\- `author` - author name(s)

\- `page\_count` - number of pages

\- `average\_rating` - average rating from Google Books

\- `thumbnail\_url` - thumbnail image URL for the book



\## How It Works

1\. The user logs into the application.

2\. The user can search for a book by entering an ISBN.

3\. The app sends a request to the Google Books API.

4\. The first result is used and saved into the SQLite database.

5\. The dashboard shows all saved books.

6\. The user can delete books from the dashboard.

7\. The user can also search by title as an extra credit feature.



\## Login Information

For this version, the login is hard-coded:

\- Username: `admin`

\- Password: `password`



\## How to Run the Project

1\. Install Flask:

&#x20;  `pip install flask`



2\. Make sure `app.py`, the `templates` folder, and the `static` folder are in the project folder.



3\. Run the application:

&#x20;  `python app.py`



4\. Open the browser and go to:

&#x20;  `http://127.0.0.1:5000`



\## Notes

This project uses the Google Books API to get book information. Some books may not have a thumbnail image, so the application will show "No Image" in that case.

