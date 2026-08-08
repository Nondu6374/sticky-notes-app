# Sticky Notes Application

A simple Django app for creating, viewing, editing, and deleting sticky notes on a board.

## Features
- Create a note with a title, content, and colour
- View all notes on a board (grid layout)
- View a single note's detail page
- Edit an existing note
- Delete a note (with confirmation)
- Django admin support for managing notes

## Project structure
```
stickynotes_project/
├── manage.py
├── requirements.txt
├── stickynotes_project/   # Project settings, root URLconf
└── notes/                 # The sticky notes app
    ├── models.py           # Note model
    ├── forms.py            # NoteForm (ModelForm)
    ├── views.py            # CRUD views
    ├── urls.py              # App URL routes
    ├── admin.py             # Admin registration
    ├── tests.py              # Unit tests (models, forms, views)
    ├── templates/notes/       # HTML templates
    └── static/notes/           # CSS
```

## Setup

1. Clone the repository and move into the project folder:
   ```
   git clone https://github.com/YOUR-USERNAME/sticknotes_project.git
   cd sticknotes_project/stickynotes_project
   ```

2. Create and activate a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate   # on Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Run migrations:
   ```
   python manage.py migrate
   ```

5. (Optional) Create a superuser to use the Django admin:
   ```
   python manage.py createsuperuser
   ```

6. Run the development server:
   ```
   python manage.py runserver
   ```

7. Visit `http://127.0.0.1:8000/` in your browser.

## Running the tests

```
python manage.py test notes
```

This runs 22 unit tests covering:
- The `Note` model (field values, default colour, string representation, ordering)
- The `NoteForm` (valid/invalid data)
- All views: list, detail, create, update, delete (both GET and POST, including
  edge cases like a missing note returning 404, and invalid form submissions
  not creating a note)

Expected output ends with:
```
Ran 22 tests in 0.0XXs

OK
```

## Notes for reviewers
- The `venv/` folder and `db.sqlite3` are intentionally excluded from this
  submission, per task instructions. Run `python manage.py migrate` to
  recreate the database.
