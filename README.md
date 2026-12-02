# Kanmind Backend

Kanmind Backend is a Django REST API for collaborative Kanban-style task management. It lets users register and authenticate, create and share boards, manage tasks through a defined workflow, and discuss tasks with comments. It is intended to be consumed by a web or mobile client.

## Contents

- [Quickstart](#quickstart)
- [Usage](#usage)
- [API Overview](#api-overview)
- [Project Structure](#project-structure)
- [Notes](#notes)
- [License](#license)

## Quickstart

### Prerequisites

- Python 3.12 or newer
- pip
- Git (only when cloning the repository)

The project uses Django 6.1, Django REST Framework, SQLite, and token authentication. SQLite is included with standard Python installations, so no separate database server is necessary for local development.

### Windows

1. Clone the repository and enter the project directory.

2. Create a virtual environment:

    ```powershell
    python -m venv .venv
    ```

3. Activate the virtual environment:

    ```powershell
    .\.venv\Scripts\Activate.ps1
    ```

4. Install the dependencies:

    ```powershell
    python -m pip install -r requirements.txt
    ```

5. Apply database migrations:

    ```powershell
    python manage.py migrate
    ```

6. Start the development server:

    ```powershell
    python manage.py runserver
    ```

### macOS

1. Clone the repository and enter the project directory.

2. Create a virtual environment:

    ```bash
    python3 -m venv .venv
    ```

3. Activate the virtual environment:

    ```bash
    source .venv/bin/activate
    ```

4. Install the dependencies:

    ```bash
    python3 -m pip install -r requirements.txt
    ```

5. Apply database migrations:

    ```bash
    python3 manage.py migrate
    ```

6. Start the development server:

    ```bash
    python3 manage.py runserver
    ```

### Authentication

7. Register a user by sending a `POST` request to `/api/registration/` with `fullname`, `email`, `password`, and `repeated_password`. The response returns a token.

8. Send that token on subsequent requests as `Authorization: Token <your-token>`.

The API is now running locally. You can create a board with `POST /api/boards/` using a body such as `{"title": "My board", "members": []}`.

## Environment Configuration

This project uses `python-dotenv` to load environment variables from a local `.env` file.

The `.env` file must be located in the project root, alongside `manage.py`.

### Required variables

Create a `.env` file with the following content:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
```

- `SECRET_KEY`: Django's secret key used for cryptographic signing. Use your own secret key.
- `DEBUG`: Enables or disables Django's debug mode. Set it to `True` for local development.

### Important notes

- The `.env` file is not included in the repository. Every developer must create their own local copy.
- Never commit your `.env` file, secret key, passwords, or other sensitive configuration to Git.
- Make sure `.env` is listed in `.gitignore`.
- The project uses `python-dotenv` to load the variables automatically when Django starts.
- Without a valid `SECRET_KEY`, the application cannot start correctly.

## Usage

### Authentication

Registration and login are public endpoints. A successful registration or login returns the user information and an authentication token. All board, task, comment, and email-lookup requests require token authentication.

Include the token on protected requests:

```text
Authorization: Token <your-token>
```

Do not commit tokens, passwords, or production configuration to version control. The included settings are for local development; before deployment, replace the Django secret key, disable debug mode, define allowed hosts, and use an appropriate production database and email backend.

### Boards and memberships

A board has one owner and zero or more members. Authenticated users can list only boards they own or belong to. Board owners and members may view and update a board; only the owner may delete it. When creating or updating a board, pass member user IDs in the `members` field.

The board list response contains calculated statistics: number of members, total tickets, to-do tickets, and high-priority tickets. The board-detail response includes member details and its tasks.

### Tasks and comments

Tasks belong to a board and support these statuses: `to-do`, `in-progress`, `review`, and `done`. Their priority is `low`, `medium`, or `high`. A task can optionally have an assignee, reviewer, and due date; assignees and reviewers must be the board owner or a board member.

Board members and owners can create tasks and comments. Task updates are allowed for board members and the owner. A task can be deleted by its creator or the board owner; comments can be deleted only by their author.

### Configuration

The development configuration lives in `core/settings.py`:

- The default database is the local `db.sqlite3` SQLite file.
- Email uses Django's console backend, so development emails are printed to the server console rather than sent.
- The custom user model authenticates with email instead of a username.
- Django REST Framework defaults to `TokenAuthentication` and requires authentication unless a view explicitly permits anonymous access.

Run `python manage.py createsuperuser` to create an administrator account for the Django admin interface.

## API Overview

| Area           | Endpoint                              | Supported operations                           |
| -------------- | ------------------------------------- | ---------------------------------------------- |
| Authentication | `/api/registration/`                  | `POST` register and receive a token            |
| Authentication | `/api/login/`                         | `POST` log in and receive a token              |
| User lookup    | `/api/email-check/?email=<email>`     | `GET` validate and find a user by email        |
| Boards         | `/api/boards/`                        | `GET` accessible boards; `POST` create a board |
| Board detail   | `/api/boards/<id>/`                   | `GET`, `PATCH`, `DELETE`                       |
| Tasks          | `/api/tasks/`                         | `POST` create a task                           |
| Assigned tasks | `/api/tasks/assigned-to-me/`          | `GET` tasks assigned to the current user       |
| Review tasks   | `/api/tasks/reviewing/`               | `GET` tasks the current user reviews           |
| Task detail    | `/api/tasks/<id>/`                    | `PATCH`, `DELETE`                              |
| Comments       | `/api/tasks/<task-id>/comments/`      | `GET`, `POST`                                  |
| Comment detail | `/api/tasks/<task-id>/comments/<id>/` | `DELETE`                                       |
| Django admin   | `/admin/`                             | Django administration interface                |

Replace `<id>` values with database IDs and `<email>` with a URL-encoded email address. Do not put authentication tokens in query parameters.

## Project Structure

```text
core/             Django project configuration and root URL routing
auth_app/         Custom email-based user model and authentication API
board_app/        Board models, permissions, serializers, and API views
task_app/         Task/comment models, permissions, serializers, and API views
manage.py         Django management entry point
requirements.txt  Pinned Python dependencies
```

## Notes

- The development server and SQLite setup are suitable for local development, not production.
- `db.sqlite3` is intentionally ignored by Git; each fresh setup should run migrations locally.
- API responses use database IDs for memberships and task relationships.

## License

No license file is currently included in this repository. Add a `LICENSE` file before distributing or reusing the project outside its intended context.
