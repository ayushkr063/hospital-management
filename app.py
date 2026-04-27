# ============================================================
#  app.py – Main Flask Application
#  Run: python app.py
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config
from models.patient_model import (
    get_all_patients,
    get_patient_by_id,
    get_dashboard_stats,
    add_patient,
    update_patient,
    delete_patient,
)

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY


# ── Helper ───────────────────────────────────────────────────

def collect_form_data(form) -> dict:
    """Extract and clean patient form fields from request.form."""
    return {
        "patient_name"  : form.get("patient_name", "").strip(),
        "age"           : form.get("age", 0),
        "gender"        : form.get("gender", ""),
        "blood_group"   : form.get("blood_group", "").strip(),
        "doctor_name"   : form.get("doctor_name", "").strip(),
        "disease"       : form.get("disease", "").strip(),
        "admission_date": form.get("admission_date", ""),
        "checkup_date"  : form.get("checkup_date", "") or None,
        "discharged"    : form.get("discharged", "No"),
        "discharge_date": form.get("discharge_date", "") or None,
    }


# ── Routes ───────────────────────────────────────────────────

@app.route("/")
def dashboard():
    """Home page – summary statistics."""
    stats = get_dashboard_stats()
    recent_patients = get_all_patients()[:5]   # latest 5
    return render_template("dashboard.html", stats=stats, patients=recent_patients)


@app.route("/patients")
def patients():
    """List all patients with optional search / filter."""
    search        = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "")
    all_patients  = get_all_patients(search=search, status_filter=status_filter)
    return render_template(
        "patients.html",
        patients      = all_patients,
        search        = search,
        status_filter = status_filter,
    )


@app.route("/add_patient", methods=["GET", "POST"])
def add_patient_route():
    """Add a new patient record."""
    if request.method == "POST":
        data = collect_form_data(request.form)

        # Basic validation
        if not data["patient_name"] or not data["admission_date"]:
            flash("Patient name and admission date are required.", "error")
            return render_template("add_patient.html", form_data=data)

        try:
            add_patient(data)
            flash(f"Patient '{data['patient_name']}' added successfully!", "success")
            return redirect(url_for("patients"))
        except Exception as e:
            flash(f"Database error: {e}", "error")
            return render_template("add_patient.html", form_data=data)

    return render_template("add_patient.html", form_data={})


@app.route("/edit_patient/<int:patient_id>", methods=["GET", "POST"])
def edit_patient_route(patient_id):
    """Edit an existing patient record."""
    patient = get_patient_by_id(patient_id)
    if not patient:
        flash("Patient not found.", "error")
        return redirect(url_for("patients"))

    if request.method == "POST":
        data = collect_form_data(request.form)

        if not data["patient_name"] or not data["admission_date"]:
            flash("Patient name and admission date are required.", "error")
            return render_template("edit_patient.html", patient=patient)

        try:
            update_patient(patient_id, data)
            flash(f"Patient '{data['patient_name']}' updated successfully!", "success")
            return redirect(url_for("patients"))
        except Exception as e:
            flash(f"Database error: {e}", "error")
            return render_template("edit_patient.html", patient=patient)

    return render_template("edit_patient.html", patient=patient)


@app.route("/delete_patient/<int:patient_id>", methods=["POST"])
def delete_patient_route(patient_id):
    """Delete a patient record (POST only for safety)."""
    patient = get_patient_by_id(patient_id)
    if patient:
        try:
            delete_patient(patient_id)
            flash(f"Patient '{patient['patient_name']}' deleted.", "success")
        except Exception as e:
            flash(f"Delete failed: {e}", "error")
    else:
        flash("Patient not found.", "error")
    return redirect(url_for("patients"))


# ── Entry Point ──────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
