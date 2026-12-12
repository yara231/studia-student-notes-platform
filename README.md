# Studia — Student Notes & Study Resources Platform

A complete, working web application built from the SRS (v1.0) for the Student Notes &
Study Resources Platform. Students submit study notes and links by subject, an admin
reviews every submission and publishes or rejects it with a reason, and the library
becomes searchable, filterable and saveable.

Everything runs locally on your own machine. No internet connection is needed, no
accounts to create, no database server to install.

- **Stack:** Python + Flask (Werkzeug for hashing and request handling), SQLite.
- **Only two dependencies:** Flask and Werkzeug. CSS, JavaScript and fonts are all
  inside `static/`, so the site looks the same offline.
- **Architecture:** MVC, three layers per the SRS class diagram
  (controller → service → repository → model), SQLite behind parameterised SQL.

---

## 1. How to run it

Requirements: Python 3.9 or newer (tested on 3.14), nothing else.

```bash
# 1. one time only, install the two dependencies
pip install -r requirements.txt

# 2. start the site
python run.py
```

That is the entire setup. `python run.py` does everything else by itself:

1. creates `data/studia.db` if it does not exist,
2. creates the tables and fills them with the demo content (subjects, students,
   approved resources, pending submissions, favorites, notifications),
3. starts the server and opens your browser at `http://127.0.0.1:5000`,
4. prints the URL and the demo logins in the terminal.

You will never see "database not found" and there is no separate initialisation step.
Stopping with `CTRL+C` and running `python run.py` again reuses the same database, so
anything you add during a demo is still there.

Useful details:

| Situation | What happens |
| --- | --- |
| Port 5000 is already used by something else | `run.py` tries 5001, 5002, ... and prints the port it actually used |
| You do not want the browser to open | `python run.py --no-browser` |
| You want a specific port | `set STUDIA_PORT=8000` (Windows) / `export STUDIA_PORT=8000` (macOS, Linux) |
| You want the demo data back from scratch | delete the file `data/studia.db` and run `python run.py` again |
| PyCharm | open the folder, set the interpreter, right-click `run.py` → Run |

---

## 2. Demo accounts

All accounts are already in the database on the first start. The same list is shown in
a box on the login page, with a "Use" button that fills the form for you.

| Role | Email | Password | What it shows |
| --- | --- | --- | --- |
| **Admin** | `admin@ecu.edu.eg` | `Admin@123` | Dr. Salma Kamel. Review queue with 5 waiting submissions, users, subjects |
| **Student** | `malak.hossam@student.ecu.edu.eg` | `Student@123` | 4 favorites and 2 unread notifications already waiting |
| Student | `sama.mohamed@student.ecu.edu.eg` | `Student@123` | 3 favorites |
| Student | `yara.ragab@student.ecu.edu.eg` | `Student@123` | 2 favorites |
| Student | `hana.diaa@student.ecu.edu.eg` | `Student@123` | 3 approved resources, 1 waiting for review |
| Student | `mariam.farid@student.ecu.edu.eg` | `Student@123` | plain account, useful for testing registration |
| Student | `omar.khaled@student.ecu.edu.eg` | `Student@123` | has a submission in the review queue |
| Student | `nour.ibrahim@student.ecu.edu.eg` | `Student@123` | has a rejected submission with a reason |
| **Deactivated** | `kareem.adel@student.ecu.edu.eg` | `Student@123` | login is refused: this account is deactivated |

Seeded content: 10 subjects, 32 approved resources (notes and links), 5 submissions
waiting for review, 2 rejected with a written reason, 11 favorites spread over four
students, and notification history for the demo student.

---

## 3. The five features, end to end

| # | Feature | Pages | What the user does |
| --- | --- | --- | --- |
| 1 | Add resource & categorise by subject | `/resources/new`, `/my-submissions` | Student picks "Text note" or "External link", writes a title, description, subject and the note or URL, submits, gets a success message, and sees the resource as *Waiting for review* |
| 2 | Admin content review | `/admin/review` | Admin opens a submission, reads the whole note or opens the link, then approves it or rejects it with a required reason |
| 3 | Search & filter | `/browse` | Student searches titles and descriptions, filters by subject and by type, gets "No study resources found" plus a clear-filters button when nothing matches |
| 4 | Favorites | `/favorites`, `/resources/<id>` | Student saves a resource with the bookmark button and removes it again; the favorites page lists them with the subject and author |
| 5 | Accounts, roles & subjects | `/login`, `/register`, `/admin/users`, `/admin/subjects` | Register, log in, log out; admin activates or deactivates accounts and adds or renames subjects |

---

## 4. Feature → FR → file map

Controllers are thin (HTTP in, HTTP out), services hold the rules, repositories hold the
SQL, models hold validation and the shape of the data.

| Feature | FRs | Controllers | Services | Repositories / models | Templates |
| --- | --- | --- | --- | --- | --- |
| 1. Add resource | FR1–FR5 | `app/controllers/student_controller.py` | `resource_service.py` | `resource_repository.py`, `models/study_resource.py`, `models/subject.py` | `student/add_resource.html`, `student/my_submissions.html`, `student/browse.html` |
| 2. Admin review | FR6–FR10 | `app/controllers/admin_controller.py` | `review_service.py`, `notification_service.py` | `resource_repository.py`, `notification_repository.py`, `models/notification.py` | `admin/review.html`, `student/notifications.html` |
| 3. Search & filter | FR11–FR13 | `student_controller.py` | `resource_service.py` | `resource_repository.py` (LIKE escaping), `subject_repository.py` | `student/browse.html`, `student/_card.html` |
| 4. Favorites | FR14–FR16 | `favorite_controller.py` | `favorite_service.py` | `favorite_repository.py`, `models/favorite.py` | `student/favorites.html`, `student/resource_details.html` |
| 5. Accounts, roles, subjects | FR17–FR19 | `auth_controller.py`, `admin_controller.py` | `auth_service.py`, `user_admin_service.py`, `subject_service.py` | `user_repository.py`, `subject_repository.py`, `models/user.py` | `auth/login.html`, `auth/register.html`, `admin/users.html`, `admin/subjects.html` |
| Access control (all pages) | NFR4, NFR5 | `app/security.py`, `before_request` in `app/__init__.py` | — | `user_repository.py` | — |
| Validation & limits | NFR6, NFR7, NFR11 | controllers | services | `models/*.py`, `config.py` | inline messages in the form templates |
| Password hashing | NFR13 | `auth_controller.py` | `auth_service.py` | `models/user.py` (`generate_password_hash`, `check_password_hash`) | — |
| Notifications | FR10, NFR3 | `notification_controller.py` | `notification_service.py` | `notification_repository.py` | `student/notifications.html`, unread badge in `base.html` |

Other files worth knowing:

```
run.py                     start script: creates the DB, seeds it, prints the URL
config.py                  every limit and path in one place (100 / 300 / 5000 ...)
app/__init__.py            app factory, blueprints, login + is_active check, CSRF, filters, error pages
app/db.py                  schema, connection handling, query helpers, first-run seeding
app/seed.py                the demo data
app/security.py            @login_required, @role_required, @student_required, @admin_required, CSRF, safe redirects
static/css/app.css         the whole design system
static/js/app.js           toasts, mobile nav, type switch, character counters, reject dialog
static/fonts/, static/img  self-hosted fonts and favicon, so the site works offline
```

---

## 5. How the SRS requirements are enforced in code

| Requirement | Where and how |
| --- | --- |
| NFR7 length limits (100 / 300 / 5000) | `config.py` + `maxlength` on the inputs + server-side check in `models/study_resource.py` and `models/user.py`. The form shows the message next to the field and keeps everything the student typed |
| NFR13 password hashing | `werkzeug.security.generate_password_hash` / `check_password_hash`, method `pbkdf2:sha256` (set in `config.py`). The database never stores a password |
| NFR5 RBAC | Every admin route carries `@admin_required`, every student route `@login_required` / `@student_required`. A student who types `/admin/review` gets a 403 page, not the queue |
| is_active at login and on every request | `auth_service.login()` refuses a deactivated account; `app/__init__.py` re-reads the user on every request and ends the session immediately if `is_active` is now false |
| NFR6 XSS | Jinja autoescaping everywhere; the app never marks user content as safe. A note containing `<script>` is displayed as text |
| NFR6 SQL injection | Every query is parameterised (`?` placeholders). Search input is never concatenated into SQL |
| Literal `%` and `_` in search | `resource_repository.like_pattern()` escapes `\`, `%` and `_` and the query uses `ESCAPE '\'`, so searching for `100%` or `a_b` finds only those literal strings |
| CSRF on every POST | `csrf_token()` in `app/security.py`; a `before_request` hook rejects any POST with a missing or wrong token (400). Every form carries a hidden field |
| Unique email and subject name, case-insensitive | Unique indexes on `lower(email)` and `lower(name)` plus a friendly check in the services, so the user sees "That email is already registered" instead of a database error |
| NFR11 no lost input | On a validation error the same template is re-rendered with the submitted values still in the fields |
| NFR10 responsive | One stylesheet, breakpoints at 1100 / 960 / 880 / 700 px; the phone layout was checked at 390 px wide |

---

## 6. If the professor asks about X

**"Walk me through the architecture."**
It is MVC with three layers, the same names as the SRS class diagram. A request hits a
controller (Blueprint), the controller calls a service that holds the business rule,
the service calls a repository that owns the SQL, and the repository returns model
objects. The controller then renders a Jinja template. So a controller never writes
SQL and a template never contains a rule.

**"Why Flask and not Django or PHP?"**
The SRS asks for a lightweight, understandable stack with only Flask and Werkzeug as
dependencies. Flask maps one-to-one onto MVC without magic, which makes the layers
visible in the code and easy to defend in a review.

**"Where is the admin check actually done?"**
`app/security.py` has `admin_required`, which reads the logged-in user from the session
and returns 403 if the role is not Admin. It is applied as a decorator on every route
in `admin_controller.py`, so a new admin page cannot forget it.

**"How do you stop a deactivated user who is already logged in?"**
`before_request` in `app/__init__.py` loads the user row on every request. If
`is_active` is false, the session is cleared and the user is sent to the login page
with "This account has been deactivated." So the block is immediate, not at next login.

**"Show me SQL injection is impossible."**
Every repository method uses `?` placeholders, including the search: the pattern is
built with `like_pattern()` and passed as a parameter. Try `' OR 1=1 --` in the search
box; it is treated as text and returns the empty state.

**"What about XSS?"**
Jinja escapes by default. Submit a note containing `<script>alert(1)</script>` and the
detail page shows the characters, and the browser does not run them.

**"Why is `%` special in search?"**
`LIKE` treats `%` as "anything" and `_` as "one character". The app escapes them with a
backslash and declares `ESCAPE '\'`, so a student searching for `100%` gets resources
containing "100%" instead of every resource.

**"How do notifications reach the student?"**
The approve and reject actions call `review_service`, which changes the status and, in
the same request, writes a `notifications` row for the author (with the rejection
reason when there is one). The unread badge in the nav reads the count on every page,
and the notifications page lists the decisions with an "Open resource" link.

**"Why SQLite?"**
The SRS is a course project that has to run on a student laptop with no server to
install. One file, no setup, and the same SQL would move to MySQL by changing the
connection layer. Foreign keys and unique indexes are declared in `app/db.py`.

**"What happens on a validation error?"**
The service returns a list of field errors, the controller re-renders the same template
with the values the student typed and the message beside the field, and the form keeps
its character counters. Nothing is lost and nothing is written to the database.

**"Which parts are beyond the SRS?"**
Self-service registration (FR17 asks for it, but the SRS has no page for it), the
`is_read` flag and mark-as-read on notifications, the decision history tab on the
review page, blocking an admin from deactivating their own account, the demo-accounts
box on the login page, and the friendly 400/403/404/500 pages. These are additions on
top of the specification, not replacements for it.

---

## 7. Project layout

```
student_notes_platform/
├── run.py                  start here
├── config.py               limits, paths, hashing method
├── requirements.txt        Flask, Werkzeug
├── README.md               this file
├── app/
│   ├── __init__.py         app factory, hooks, filters, error handlers
│   ├── db.py               schema + connection + seeding trigger
│   ├── seed.py             demo data
│   ├── security.py         login/role decorators, CSRF, safe redirects
│   ├── models/             User/Student/Admin, Subject, StudyResource, Favorite, Notification
│   ├── repositories/       all SQL
│   ├── services/           all business rules
│   └── controllers/        all routes (Blueprints)
├── templates/              Jinja views, one folder per area
├── static/                 css, js, fonts, favicon
└── data/                   studia.db appears here on the first run
```

## 8. Troubleshooting

- **`pip` is not recognised** — on Windows use `py -m pip install -r requirements.txt`
  and `py run.py`.
- **Port already in use** — nothing to do, `run.py` picks the next free port and prints it.
- **I broke the demo data** — delete `data/studia.db` and start again; the seed is rebuilt.
- **Nothing appears in the browser** — copy the URL printed in the terminal
  (`http://127.0.0.1:5000` or the port shown there).
