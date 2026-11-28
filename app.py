"""
Student Management System - compact four-file Django project.
Run: python app.py runserver
"""
import os
import sys
from html import escape

from django.conf import settings

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if not settings.configured:
    settings.configure(
        SECRET_KEY="development-only-change-before-deployment",
        DEBUG=True,
        ALLOWED_HOSTS=["localhost", "127.0.0.1"],
        ROOT_URLCONF=__name__,
        MIDDLEWARE=[
            "django.middleware.security.SecurityMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
        ],
        INSTALLED_APPS=["django.contrib.contenttypes"],
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": os.path.join(BASE_DIR, "students.sqlite3"),
            }
        },
        TEMPLATES=[{
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "DIRS": [],
            "APP_DIRS": False,
            "OPTIONS": {"context_processors": []},
        }],
        USE_TZ=True,
    )

import django
django.setup()

from django.db import connection
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path
from django.utils.html import format_html
from django.views.decorators.http import require_POST
from django.middleware.csrf import get_token
from student_model import Student

# Create the table automatically for this compact learning project.
with connection.cursor() as cursor:
    existing_tables = connection.introspection.table_names(cursor)
if Student._meta.db_table not in existing_tables:
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Student)


def page(content, title="Student Management System"):
    return HttpResponse(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
body{{font-family:Arial,sans-serif;background:#f2f5fa;color:#243247;margin:0}}
header{{background:#172b4d;color:white;padding:18px 6%;font-size:22px;font-weight:bold}}
main{{max-width:1050px;margin:32px auto;padding:0 18px}}
.card{{background:white;padding:24px;border-radius:12px;box-shadow:0 3px 15px #0001;margin-bottom:20px}}
input{{padding:10px;border:1px solid #ccd3df;border-radius:6px;width:100%;box-sizing:border-box;margin:6px 0 14px}}
button,.btn{{background:#3157c8;color:white;padding:10px 15px;border:0;border-radius:6px;text-decoration:none;cursor:pointer;display:inline-block}}
.secondary{{background:#64748b}} .danger{{background:#c0392b}}
table{{width:100%;border-collapse:collapse}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #e6eaf0}}
a{{color:#3157c8}} .muted{{color:#667085}}
</style></head><body><header>🎓 Student Management System</header>
<main>{content}</main></body></html>""")


def dashboard(request):
    query = request.GET.get("q", "").strip()
    students = Student.objects.all()
    if query:
        from django.db.models import Q
        students = students.filter(
            Q(full_name__icontains=query) |
            Q(roll_number__icontains=query) |
            Q(email__icontains=query) |
            Q(department__icontains=query)
        )
    rows = "".join(
        f"<tr><td>{escape(s.roll_number)}</td><td>{escape(s.full_name)}</td>"
        f"<td>{escape(s.email)}</td><td>{escape(s.department)}</td><td>{s.year}</td>"
        f"<td><a href='/edit/{s.id}/'>Edit</a> | "
        f"<form style='display:inline' method='post' action='/delete/{s.id}/'>"
        f"<input type='hidden' name='csrfmiddlewaretoken' value='{get_token(request)}'>"
        f"<button class='danger' type='submit'>Delete</button></form></td></tr>"
        for s in students
    ) or "<tr><td colspan='6' class='muted'>No student records yet.</td></tr>"
    content = f"""
    <div class='card'><h1>Dashboard</h1><h2>Total Students: {Student.objects.count()}</h2>
    <a class='btn' href='/add/'>+ Add Student</a></div>
    <div class='card'><form method='get'><input name='q' placeholder='Search students...' value='{escape(query)}'>
    <button>Search</button> <a class='btn secondary' href='/'>Clear</a></form>
    <div style='overflow-x:auto'><table><tr><th>Roll No.</th><th>Name</th><th>Email</th>
    <th>Department</th><th>Year</th><th>Actions</th></tr>{rows}</table></div></div>"""
    return page(content, "Dashboard")


def student_form(request, student_id=None):
    student = Student.objects.filter(pk=student_id).first() if student_id else None
    if student_id and student is None:
        return page("<div class='card'>Student not found. <a href='/'>Go back</a></div>"), 404

    if request.method == "POST":
        data = {
            "roll_number": request.POST.get("roll_number", "").strip(),
            "full_name": request.POST.get("full_name", "").strip(),
            "email": request.POST.get("email", "").strip(),
            "department": request.POST.get("department", "").strip(),
            "year": request.POST.get("year", "1").strip(),
        }
        try:
            if not all(data[k] for k in ("roll_number", "full_name", "email", "department")):
                raise ValueError("Please fill in all required fields.")
            data["year"] = int(data["year"])
            if data["year"] < 1 or data["year"] > 6:
                raise ValueError("Year must be between 1 and 6.")
            if student:
                for key, value in data.items():
                    setattr(student, key, value)
                student.save()
            else:
                Student.objects.create(**data)
            return HttpResponseRedirect("/")
        except Exception as exc:
            error = f"<p style='color:#c0392b'>{escape(str(exc))}</p>"
    else:
        data = {
            "roll_number": student.roll_number if student else "",
            "full_name": student.full_name if student else "",
            "email": student.email if student else "",
            "department": student.department if student else "",
            "year": student.year if student else 1,
        }
        error = ""

    fields = ""
    labels = [("roll_number", "Roll Number"), ("full_name", "Full Name"),
              ("email", "Email"), ("department", "Department"), ("year", "Year")]
    for key, label in labels:
        fields += f"<label>{label}</label><input name='{key}' value='{escape(str(data[key]))}' required>"
    heading = "Edit Student" if student else "Add Student"
    content = f"""<div class='card'><h1>{heading}</h1>{error}
    <form method='post'><input type='hidden' name='csrfmiddlewaretoken' value='{get_token(request)}'>
    {fields}<button type='submit'>Save Student</button> <a class='btn secondary' href='/'>Cancel</a>
    </form></div>"""
    return page(content, heading)


@require_POST
def delete_student(request, student_id):
    Student.objects.filter(pk=student_id).delete()
    return HttpResponseRedirect("/")


urlpatterns = [
    path("", dashboard),
    path("add/", student_form),
    path("edit/<int:student_id>/", student_form),
    path("delete/<int:student_id>/", delete_student),
]

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "student_management_settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
