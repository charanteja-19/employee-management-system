# Employee Management System

A web-based application to manage employee details, departments and records.
Built with **Python, Flask, MySQL, HTML, CSS and JavaScript**.

## Features
- **Employee registration**: add employees with name, email, phone, job title, department, salary, hire date and status
- **Updating records**: edit any employee, delete with a confirmation prompt
- **Searching**: search by name, email or job title (multi-word search works, e.g. `ananya senior`)
- **Filtering and sorting**: filter by department and status, sort by name, department, hire date or salary
- **Pagination**: 10 employees per page
- **Departments**: add departments, see headcount, delete empty departments (departments with staff are protected)
- **Dashboard**: total and active employees, average salary, headcount per department, recent hires
- **Validation**: checked in the browser (JavaScript) and again on the server (Python)
- **Security basics**: parameterised SQL queries (no SQL injection), CSRF tokens on every form, escaped output, passwords kept in `.env`

## Project structure
```
employee-management-system/
├── app.py                  # Flask routes, validation, search logic
├── db.py                   # MySQL connection helpers
├── init_db.py              # creates the database, tables and sample data
├── requirements.txt
├── .env.example            # copy to .env and add your MySQL details
├── database/
│   ├── schema.sql          # tables: departments, employees
│   └── sample_data.sql     # 5 departments, 12 employees
├── templates/              # HTML (Jinja2)
└── static/
    ├── css/style.css
    └── js/app.js
```

## Database design
| Table | Columns |
|---|---|
| `departments` | id, name (unique), location, created_at |
| `employees` | id, first_name, last_name, email (unique), phone, job_title, department_id (foreign key), salary, hire_date, status, created_at, updated_at |

Each employee belongs to one department. A department with employees cannot be deleted (`ON DELETE RESTRICT`).

## Setup

**You need:** Python 3.9+ and MySQL 8 (or MariaDB 10+) running on your computer.

```bash
# 1. Get the code
git clone https://github.com/YOUR-USERNAME/employee-management-system.git
cd employee-management-system

# 2. Create a virtual environment and install packages
python -m venv venv
venv\Scripts\activate            # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt

# 3. Add your MySQL details
copy .env.example .env           # Windows   (Mac/Linux: cp .env.example .env)
# open .env and set DB_PASSWORD (and SECRET_KEY)

# 4. Create the database, tables and sample data
python init_db.py                # add --no-sample for an empty database

# 5. Run the app
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

Prefer MySQL Workbench? Run `database/schema.sql`, then `database/sample_data.sql`.

## Main pages
| URL | What it does |
|---|---|
| `/` | Dashboard |
| `/employees` | List, search, filter, sort |
| `/employees/add` | Register a new employee |
| `/employees/<id>/edit` | Update an employee |
| `/departments` | Manage departments |

## Screenshots
Add screenshots to `docs/screenshots/` and show them here:
`![Employees page](docs/screenshots/employees.png)`

## Ideas for improvement
- Login and roles (admin / HR)
- Export employees to CSV or Excel
- Employee photos and document uploads
- Attendance and leave tracking

## Notes
- `app.run(debug=True)` is for local development only. Turn debug off before deploying.
- Salary is shown in Indian rupees (₹) per year. Change the `money` filter in `app.py` to use another currency.
