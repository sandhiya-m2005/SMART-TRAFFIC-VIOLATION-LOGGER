from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import qrcode
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///traffic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==============================
# Database Model
# ==============================

class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), nullable=False)
    violation_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    fine_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Unpaid")

# Create DB
with app.app_context():
    db.create_all()

# ==============================
# Home Route
# ==============================

@app.route('/')
def home():
    return redirect(url_for('add_violation'))

# ==============================
# Add Violation
# ==============================

@app.route('/add', methods=['GET', 'POST'])
def add_violation():
    if request.method == 'POST':
        vehicle_number = request.form['vehicle_number']
        violation_type = request.form['violation_type']
        location = request.form['location']
        date = datetime.strptime(request.form['date'], "%Y-%m-%d")
        fine_amount = float(request.form['fine_amount'])

        violation = Violation(
            vehicle_number=vehicle_number,
            violation_type=violation_type,
            location=location,
            date=date,
            fine_amount=fine_amount
        )

        db.session.add(violation)
        db.session.commit()

        # Generate QR Code
        qr_folder = "static/qr_codes"
        if not os.path.exists(qr_folder):
            os.makedirs(qr_folder)

        qr_url = url_for('check_status', violation_id=violation.id, _external=True)
        img = qrcode.make(qr_url)
        img.save(f"{qr_folder}/{violation.id}.png")

        return redirect(url_for('check_status', violation_id=violation.id))

    return render_template('add_violation.html')

# ==============================
# Search Violations
# ==============================

@app.route('/search', methods=['GET', 'POST'])
def search():
    violations = []
    if request.method == 'POST':
        vehicle_number = request.form['vehicle_number']
        violations = Violation.query.filter_by(vehicle_number=vehicle_number).all()

    return render_template('search.html', violations=violations)

# ==============================
# Update Status
# ==============================

@app.route('/update/<int:violation_id>')
def update_status(violation_id):
    violation = Violation.query.get_or_404(violation_id)
    violation.status = "Paid"
    db.session.commit()
    return redirect(url_for('check_status', violation_id=violation_id))

# ==============================
# Public Status Page
# ==============================

@app.route('/status/<int:violation_id>')
def check_status(violation_id):
    violation = Violation.query.get_or_404(violation_id)
    return render_template('status.html', violation=violation)

# ==============================
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)