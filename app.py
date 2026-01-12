from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy



app = Flask(__name__)
app.secret_key = "hrms_secret_key"

# database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hrms.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Employee table
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    department = db.Column(db.String(100))
    email = db.Column(db.String(100))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    date = db.Column(db.String(20))
    in_time = db.Column(db.String(10))
    out_time = db.Column(db.String(10))

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/add-employee", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form["name"].strip()
        department = request.form["department"].strip()
        email = request.form["email"].strip()

        if not name or not department or not email:
            flash("All fields are required ❌")
            return redirect(url_for("add_employee"))

        if "@" not in email or "." not in email:
            flash("Invalid email address ❌")
            return redirect(url_for("add_employee"))

        new_employee = Employee(
            name=name,
            department=department,
            email=email
        )
        db.session.add(new_employee)
        db.session.commit()

        flash("Employee added successfully ✅")
        return redirect(url_for("employees"))

    return render_template("add_employee.html")


        
@app.route("/employees")
def employees():
    all_employees = Employee.query.all()
    return render_template("employees.html", employees=all_employees)

@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if request.method == "POST":
        employee_id = request.form["employee_id"]
        date = request.form["date"]
        in_time = request.form["in_time"]
        out_time = request.form["out_time"]

        record = Attendance(
            employee_id=employee_id,
            date=date,
            in_time=in_time,
            out_time=out_time
        )

        db.session.add(record)
        db.session.commit()

        return "Attendance saved ✅"

    return render_template("attendance.html")
@app.route("/attendance-list")
def attendance_list():
    records = Attendance.query.all()
    return render_template("attendance_list.html", records=records)
@app.route("/delete/<int:id>")
def delete_employee(id):
    emp = Employee.query.get(id)
    db.session.delete(emp)
    db.session.commit()
    return "Employee deleted successfully ❌ <br><a href='/employees'>Go Back</a>"
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    employee = Employee.query.get(id)

    if request.method == "POST":
        employee.name = request.form["name"]
        employee.department = request.form["department"]
        employee.email = request.form["email"]

        db.session.commit()
        return "Employee updated successfully ✅ <br><a href='/employees'>Go Back</a>"

    return render_template("edit_employee.html", employee=employee)
from sqlalchemy import func

@app.route("/report")
def report():
    data = db.session.query(
        Employee.department,
        func.count(Employee.id)
    ).group_by(Employee.department).all()

    return render_template("report.html", data=data)

@app.route("/api/employees", methods=["GET"])
def api_get_employees():
    employees = Employee.query.all()

    return jsonify([
        {
            "id": emp.id,
            "name": emp.name,
            "department": emp.department,
            "email": emp.email
        }
        for emp in employees
    ])

if __name__ == "__main__":
    app.run()

