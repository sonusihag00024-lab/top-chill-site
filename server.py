from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SECRET_KEY'] = 'supersecretkey'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ==========================
# DATABASE MODELS
# ==========================

class Server(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    invite = db.Column(db.String(200))
    icon = db.Column(db.String(300))
    banner = db.Column(db.String(300))


# Simple admin user
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))  # plaintext for simplicity (not for production!)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# ==========================
# ROUTES
# ==========================

@app.route("/")
def home():
    servers = Server.query.all()
    return render_template("index.html", servers=servers)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            login_user(user)
            return redirect(url_for("admin"))
        return "Invalid credentials!"
    return '''
    <h2>Admin Login</h2>
    <form method="POST">
        <input name="email" placeholder="Email"><br>
        <input name="password" placeholder="Password" type="password"><br>
        <button type="submit">Login</button>
    </form>
    '''


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    if request.method == "POST":
        server_id = request.form.get("server_id")
        if server_id:
            # edit existing server
            server = Server.query.get(int(server_id))
            if server:
                server.name = request.form.get("name")
                server.invite = request.form.get("invite")
                server.icon = request.form.get("icon")
                server.banner = request.form.get("banner")
        else:
            # add new server
            new = Server(
                name=request.form.get("name"),
                invite=request.form.get("invite"),
                icon=request.form.get("icon"),
                banner=request.form.get("banner")
            )
            db.session.add(new)
        db.session.commit()
        return redirect(url_for("admin"))

    servers = Server.query.all()
    return render_template("admin.html", servers=servers)

# ==========================
# MAIN
# ==========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # auto-create DB and tables if missing
        # CREATE DEFAULT ADMIN if not exists
        if not User.query.filter_by(email="admin@topchill.com").first():
            admin_user = User(email="admin@topchill.com", password="PANNEL.EXE")
            db.session.add(admin_user)
            db.session.commit()
    app.run(host="0.0.0.0", port=5000, debug=True)
