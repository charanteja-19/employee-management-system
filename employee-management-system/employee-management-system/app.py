"""Employee Management System - Flask + MySQL.

Run:  python app.py   then open http://127.0.0.1:5000
"""
import math
import os
import re
import secrets
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv is optional; plain environment variables still work
    pass

import db

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
    DB_HOST=os.environ.get("DB_HOST", "localhost"),
    DB_PORT=int(os.environ.get("DB_PORT", "3306")),
    DB_USER=os.environ.get("DB_USER", "root"),
    DB_PASSWORD=os.environ.get("DB_PASSWORD", ""),
    DB_NAME=os.environ.get("DB_NAME", "employee_db"),
)
db.init_app(app)

PER_PAGE = 10
STATUSES = ["Active", "On leave", "Resigned"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s()]{7,20}$")
MAX_SALARY = Decimal("99999999.99")

# Whitelist for ORDER BY (never put user input straight into SQL)
SORTS = {
    "name": "e.last_name {d}, e.first_name {d}",
    "department": "d.name {d}, e.last_name {d}",
    "hire_date": "e.hire_date {d}, e.id {d}",
    "salary": "e.salary {d}, e.id {d}",
}


# --------------------------------------------------------------------------
# Security: CSRF protection for every POST form
# --------------------------------------------------------------------------
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def csrf_protect():
    if request.method == "POST":
        sent = request.form.get("_csrf", "")
        if not sent or not secrets.compare_digest(sent, session.get("_csrf", "")):
            abort(400)


# --------------------------------------------------------------------------
# Template helpers
# --------------------------------------------------------------------------
@app.template_filter("money")
def money_filter(value):
    return "₹{:,.0f}".format(float(value or 0))


@app.template_filter("fmt_date")
def date_filter(value):
    if not value:
        return ""
    if isinstance(value, str):
        value = datetime.strptime(value[:10], "%Y-%m-%d")
    return value.strftime("%d %b %Y")


@app.template_filter("iso_date")
def iso_date_filter(value):
    return value.isoformat() if hasattr(value, "isoformat") else (value or "")


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------
def validate_employee(form, employee_id=None):
    """Return (clean_values, errors). errors is empty when the form is valid."""
    fields = ("first_name", "last_name", "email", "phone", "job_title",
              "department_id", "salary", "hire_date", "status")
    data = {f: (form.get(f) or "").strip() for f in fields}
    data["email"] = data["email"].lower()
    errors = {}

    for field, label, limit in (("first_name", "First name", 50), ("last_name", "Last name", 50),
                                ("job_title", "Job title", 80)):
        if not data[field]:
            errors[field] = f"{label} is required."
        elif len(data[field]) > limit:
            errors[field] = f"{label} must be {limit} characters or fewer."

    if not data["email"]:
        errors["email"] = "Email is required."
    elif len(data["email"]) > 120 or not EMAIL_RE.match(data["email"]):
        errors["email"] = "Enter a valid email address, for example name@company.com."
    else:
        taken = db.query("SELECT id FROM employees WHERE email = %s", (data["email"],), one=True)
        if taken and str(taken["id"]) != str(employee_id):
            errors["email"] = "Another employee already uses this email."

    if data["phone"] and not PHONE_RE.match(data["phone"]):
        errors["phone"] = "Use 7-20 digits. You can include +, spaces, - and brackets."

    try:
        dept_id = int(data["department_id"])
        if not db.query("SELECT id FROM departments WHERE id = %s", (dept_id,), one=True):
            raise ValueError
    except ValueError:
        errors["department_id"] = "Choose a department."

    try:
        salary = Decimal(data["salary"])
        if not salary.is_finite() or salary < 0 or salary > MAX_SALARY:
            raise InvalidOperation
        data["salary"] = str(salary.quantize(Decimal("0.01")))
    except InvalidOperation:
        errors["salary"] = "Enter a salary between 0 and 99,999,999.99."

    try:
        hired = datetime.strptime(data["hire_date"], "%Y-%m-%d").date()
        if hired > date.today():
            errors["hire_date"] = "Hire date can't be in the future."
    except ValueError:
        errors["hire_date"] = "Enter a valid hire date."

    if data["status"] not in STATUSES:
        errors["status"] = "Choose a status."

    return data, errors


def validate_department(form):
    name = (form.get("name") or "").strip()
    location = (form.get("location") or "").strip()
    if not name:
        return name, location, "Department name is required."
    if len(name) > 80 or len(location) > 80:
        return name, location, "Name and location must be 80 characters or fewer."
    if db.query("SELECT id FROM departments WHERE name = %s", (name,), one=True):
        return name, location, f"A department called {name} already exists."
    return name, location, None


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
@app.route("/")
def dashboard():
    stats = db.query(
        """SELECT COUNT(*) AS total,
                  SUM(status = 'Active') AS active,
                  AVG(CASE WHEN status <> 'Resigned' THEN salary END) AS avg_salary
           FROM employees""",
        one=True,
    )
    dept_count = db.query("SELECT COUNT(*) AS n FROM departments", one=True)["n"]
    by_department = db.query(
        """SELECT d.id, d.name, COUNT(e.id) AS headcount
           FROM departments d LEFT JOIN employees e ON e.department_id = d.id
           GROUP BY d.id, d.name
           ORDER BY headcount DESC, d.name"""
    )
    recent = db.query(
        """SELECT e.id, e.first_name, e.last_name, e.job_title, e.hire_date, d.name AS department_name
           FROM employees e JOIN departments d ON d.id = e.department_id
           ORDER BY e.hire_date DESC, e.id DESC LIMIT 5"""
    )
    max_headcount = max([r["headcount"] for r in by_department] or [1]) or 1
    return render_template("dashboard.html", stats=stats, dept_count=dept_count,
                           by_department=by_department, recent=recent, max_headcount=max_headcount)


# --------------------------------------------------------------------------
# Employees: list + search + filter + sort + pagination
# --------------------------------------------------------------------------
@app.route("/employees")
def employees():
    q = request.args.get("q", "").strip()
    dept = request.args.get("department", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "name")
    direction = "DESC" if request.args.get("dir") == "desc" else "ASC"
    if sort not in SORTS:
        sort = "name"

    where, args = [], []
    for word in q.split():  # every word must match first name, last name, email or job title
        like = f"%{word}%"
        where.append("(e.first_name LIKE %s OR e.last_name LIKE %s OR e.email LIKE %s OR e.job_title LIKE %s)")
        args += [like] * 4
    if dept.isdigit():
        where.append("e.department_id = %s")
        args.append(int(dept))
    if status in STATUSES:
        where.append("e.status = %s")
        args.append(status)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    total = db.query(f"SELECT COUNT(*) AS n FROM employees e {where_sql}", args, one=True)["n"]
    pages = max(1, math.ceil(total / PER_PAGE))
    page = min(max(request.args.get("page", 1, type=int), 1), pages)

    rows = db.query(
        f"""SELECT e.*, d.name AS department_name
            FROM employees e JOIN departments d ON d.id = e.department_id
            {where_sql}
            ORDER BY {SORTS[sort].format(d=direction)}
            LIMIT %s OFFSET %s""",
        args + [PER_PAGE, (page - 1) * PER_PAGE],
    )
    departments_ = db.query("SELECT id, name FROM departments ORDER BY name")
    return render_template(
        "employees.html", rows=rows, departments=departments_, statuses=STATUSES,
        q=q, dept=dept, status=status, sort=sort, direction=direction.lower(),
        page=page, pages=pages, total=total,
        first=(page - 1) * PER_PAGE + 1 if total else 0, last=min(page * PER_PAGE, total),
    )


# --------------------------------------------------------------------------
# Employees: add / edit / delete
# --------------------------------------------------------------------------
def form_context(**extra):
    ctx = {"departments": db.query("SELECT id, name FROM departments ORDER BY name"), "statuses": STATUSES,
           "today": date.today().isoformat()}
    ctx.update(extra)
    return ctx


@app.route("/employees/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        data, errors = validate_employee(request.form)
        if not errors:
            db.execute(
                """INSERT INTO employees
                   (first_name, last_name, email, phone, job_title, department_id, salary, hire_date, status)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (data["first_name"], data["last_name"], data["email"], data["phone"] or None,
                 data["job_title"], int(data["department_id"]), data["salary"], data["hire_date"], data["status"]),
            )
            flash(f"{data['first_name']} {data['last_name']} was added.", "success")
            return redirect(url_for("employees"))
        return render_template("employee_form.html", **form_context(form=data, errors=errors, mode="add")), 422

    blank = {"status": "Active", "hire_date": date.today().isoformat()}
    return render_template("employee_form.html", **form_context(form=blank, errors={}, mode="add"))


@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
def edit_employee(employee_id):
    employee = db.query("SELECT * FROM employees WHERE id = %s", (employee_id,), one=True)
    if not employee:
        abort(404)

    if request.method == "POST":
        data, errors = validate_employee(request.form, employee_id)
        if not errors:
            db.execute(
                """UPDATE employees SET first_name=%s, last_name=%s, email=%s, phone=%s, job_title=%s,
                          department_id=%s, salary=%s, hire_date=%s, status=%s
                   WHERE id = %s""",
                (data["first_name"], data["last_name"], data["email"], data["phone"] or None,
                 data["job_title"], int(data["department_id"]), data["salary"], data["hire_date"],
                 data["status"], employee_id),
            )
            flash(f"{data['first_name']} {data['last_name']} was updated.", "success")
            return redirect(url_for("employees"))
        return render_template("employee_form.html",
                               **form_context(form=data, errors=errors, mode="edit", employee=employee)), 422

    return render_template("employee_form.html", **form_context(form=employee, errors={}, mode="edit", employee=employee))


@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
def delete_employee(employee_id):
    employee = db.query("SELECT first_name, last_name FROM employees WHERE id = %s", (employee_id,), one=True)
    if not employee:
        abort(404)
    db.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
    flash(f"{employee['first_name']} {employee['last_name']} was deleted.", "success")
    target = request.form.get("next", "")
    if not target.startswith("/") or target.startswith("//"):  # only allow local redirects
        target = url_for("employees")
    return redirect(target)


# --------------------------------------------------------------------------
# Departments
# --------------------------------------------------------------------------
@app.route("/departments")
def departments():
    rows = db.query(
        """SELECT d.id, d.name, d.location, COUNT(e.id) AS headcount
           FROM departments d LEFT JOIN employees e ON e.department_id = d.id
           GROUP BY d.id, d.name, d.location ORDER BY d.name"""
    )
    return render_template("departments.html", rows=rows, form={}, error=None)


@app.route("/departments/add", methods=["POST"])
def add_department():
    name, location, error = validate_department(request.form)
    if error:
        rows = db.query(
            """SELECT d.id, d.name, d.location, COUNT(e.id) AS headcount
               FROM departments d LEFT JOIN employees e ON e.department_id = d.id
               GROUP BY d.id, d.name, d.location ORDER BY d.name"""
        )
        return render_template("departments.html", rows=rows, form={"name": name, "location": location},
                               error=error), 422
    db.execute("INSERT INTO departments (name, location) VALUES (%s, %s)", (name, location or None))
    flash(f"{name} department was added.", "success")
    return redirect(url_for("departments"))


@app.route("/departments/<int:department_id>/delete", methods=["POST"])
def delete_department(department_id):
    dept = db.query("SELECT name FROM departments WHERE id = %s", (department_id,), one=True)
    if not dept:
        abort(404)
    count = db.query("SELECT COUNT(*) AS n FROM employees WHERE department_id = %s", (department_id,), one=True)["n"]
    if count:
        flash(f"{dept['name']} still has {count} employee(s). Move or delete them first.", "error")
    else:
        db.execute("DELETE FROM departments WHERE id = %s", (department_id,))
        flash(f"{dept['name']} department was deleted.", "success")
    return redirect(url_for("departments"))


# --------------------------------------------------------------------------
# Error pages
# --------------------------------------------------------------------------
@app.errorhandler(400)
def bad_request(_e):
    return render_template("error.html", code=400, title="Request couldn't be verified",
                           message="Your session may have expired. Go back, refresh the page and try again."), 400


@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", code=404, title="Page not found",
                           message="That page or record doesn't exist. It may have been deleted."), 404


if __name__ == "__main__":
    # debug=True is for local development only. Turn it off in production.
    app.run(debug=True)
