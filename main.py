import os
import uuid
import time
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_apscheduler import APScheduler
# Tool imports
from tools.image_to_pdf import image_to_pdf
from tools.pdf_to_images import pdf_to_images
from tools.merge_pdf import merge_pdf
from tools.split_pdf_to_image import split_pdf
from tools.pdf_to_word import pdf_to_word
from tools.rotate_pdf import rotate_pdf
from tools.protect_pdf import protect_pdf
from tools.compress_pdf import compress_pdf

# making sure folders exist
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)
        print(f"Created folder: {folder}")
# 1. Initialize App and Extensions
app = Flask(__name__)
scheduler = APScheduler()
db = SQLAlchemy()
login_manager = LoginManager()

# 2. Configurations
app.config['SECRET_KEY'] = 'dev-secret-key-123' # Change this for production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 3. Initialize Extensions with App
db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login' # Redirect here if @login_required is triggered

# 4. User Model for Database
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 5. Setup Folders and Database
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

# This creates the database file (database.db) automatically if it doesn't exist
with app.app_context():
    db.create_all()



# --- file cleanup ---
def cleanup_files():
    """Loops through folders and deletes files older than 1 hour."""
    current_time = time.time()
    folders = ["uploads", "outputs"]
    
    for folder in folders:
        # Ensure folders exist before checking
        if not os.path.exists(folder):
            continue
            
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            
            try:
                # Get the last modified time of the file
                file_age = os.path.getmtime(file_path)
                
                # 3600 seconds = 1 hour
                if (current_time - file_age) > 3600:
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                        print(f"Cleanup: Removed expired file {filename}")
            except Exception as e:
                print(f"Cleanup Error on {filename}: {e}")

# 2. Configure and Start the Scheduler
app.config['SCHEDULER_API_ENABLED'] = True
scheduler.init_app(app)
scheduler.start()

# 3. Schedule the task (Runs every 10 minutes)
@scheduler.task('interval', id='file_cleanup_job', minutes=10)
def scheduled_cleanup():
    print("Running scheduled file cleanup...")
    cleanup_files()
# --- AUTHENTICATION ROUTES ---

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash("Username already exists!", "error")
            return redirect(url_for("register"))

        # Hash password and save user
        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))
    
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("index"))
        
        flash("Invalid credentials", "error")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))

# --- FRONTEND ROUTES ---

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/image-to-pdf")
def image_to_pdf_frontend():
    return render_template("image_to_pdf.html")

@app.route("/pdf-to-images")
def pdf_to_images_frontend():
    return render_template("pdf_to_images.html")

@app.route("/merge-pdf")
def merge_pdf_frontend():
    return render_template("merge_pdf.html")

@app.route("/split-pdf")
def split_pdf_frontend():
    return render_template("split_pdf.html")

@app.route("/pdf-to-word")
def pdf_to_word_frontend():
    return render_template("pdf_to_word.html")

@app.route("/rotate-pdf")
def rotate_pdf_frontend():
    return render_template("rotate_pdf.html")

@app.route("/protect-pdf")
def protect_pdf_frontend():
    return render_template("protect_pdf.html")

@app.route("/compress-pdf")
def compress_pdf_frontend():
    return render_template("compress_pdf.html")
# --- API ROUTES ---

app.add_url_rule("/api/image-to-pdf", view_func=image_to_pdf, methods=["POST"])
app.add_url_rule("/api/pdf-to-images", view_func=pdf_to_images, methods=["POST"], strict_slashes=False)
app.add_url_rule("/api/merge-pdf", view_func=merge_pdf, methods=["POST"])
app.add_url_rule("/api/split-pdf-to-image", view_func=split_pdf, methods=["POST"])
app.add_url_rule("/api/pdf-to-word", view_func=pdf_to_word, methods=["POST"])
app.add_url_rule("/api/rotate-pdf", view_func=rotate_pdf, methods=["POST"])
app.add_url_rule("/api/protect-pdf", view_func=protect_pdf, methods=["POST"])
app.add_url_rule("/api/compress-pdf", view_func=compress_pdf, methods=["POST"])

if __name__ == "__main__":
    app.run(debug=True)