"""
Script til hjemmeside. Indeholder loginsystem, FLASK, API, Database forbindelse
"""
from flask import Flask, render_template, url_for, request, redirect
from flask_httpauth import HTTPTokenAuth
import pam
from flask_login import UserMixin, LoginManager, login_required, logout_user, login_user
import psycopg2



app = Flask(__name__)
#Burde vi en secretfil, men vi laver det hardcoded.
app.config['SECRET_KEY'] = "kachong"
auth = HTTPTokenAuth(scheme="Bearer")


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

#Vi nedarver UserMixin objekterne for at kunne bruge is_authenticate..
class User(UserMixin):
    def __init__(self, username):
        self.id = username


@login_manager.user_loader
def load_user(user_id):
    return User(user_id)





tokens = ['cleartoken']

@auth.verify_token
def verify_token(token):
    if token in tokens:
        return(True)
    else:
        return None







@app.route("/") #@ = Decorator
def home():
    return render_template("home.html")



@app.route("/login", methods=['POST', 'GET'])
def login():
    """
    Login siden for flask.
    Får info om hjemmesiden og indlæser vores login.html skabelon.
    Tjekker hvilket input der bliver indtastet i vores username og password form.
    Tjekker om de indtastede brugernavne er i Linux via PAM
    Hvis ja kommer man tilbage til home med login, ellers genindlæser loginsiden
    """
    if request.method == "GET":
        return render_template("login.html")
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        p = pam.pam()
        if p.authenticate(username, password, service='login',
                          print_failure_messages=True):
            login_user(User(username))
            return redirect(url_for("home"))
        else:
            return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))





#DB connect
def db_connect():
    conn = psycopg2.connect(host='localhost',
                            database='lokaldb',
                            user='postgres',
                            password='voreskode')
    return conn


@app.route("/data")
@login_required
def data():
    """
    Datasiden hvor vores målinger står.
    Er låst bag @login_required, opretter forbindelse til localdb og fetcher dataen
    """
    conn = None
    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute('SELECT id, co2_ppm, temperature, window_status, ' \
                    'time FROM data ORDER BY time DESC LIMIT 50')
        data = cur.fetchall()
        return render_template("data.html", data=data)
    except psycopg2.Error as e:
        print("Fejl:", e)
        return "Forbindelse fejlet"
    finally:
        if conn is not None:
            conn.close() #Lukker også for cur ifølge dokumentation


@app.route("/api/seneste", methods= ['GET'])
@auth.login_required
def seneste_til_api():
    """
    Denne API har til formål at lave vores data fra lokaldb tilgængeligt i JSON format.
    """
    conn = db_connect()
    cur = conn.cursor()
    cur.execute('SELECT id, co2_ppm, temperature, window_status, ' \
                'time FROM data ORDER BY time DESC LIMIT 1')
    rows = cur.fetchall()
    columns = [col[0]for col in cur.description]
    data = [dict(zip(columns, row)) for row in rows]
    cur.close()
    conn.close()
    return data


if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=False, port=5000,)
