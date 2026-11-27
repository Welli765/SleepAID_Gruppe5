from flask import Flask, render_template, url_for, request, redirect, current_app
from flask_httpauth import HTTPTokenAuth
import pam 
import os #SVEND
from flask_login import UserMixin, LoginManager, login_required, logout_user, login_user 
from authlib.jose import jwt, JoseError
import secrets
import psycopg2
import json



app = Flask(__name__)
app.config['SECRET_KEY'] = "kachong" #Dette skal ligges i en secret fil, men vi laver alt hardcoded.
auth = HTTPTokenAuth(scheme="Bearer")


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

#login_manager.session_protection = "strong"
login_manager.session_protection = "basic" # Cookie session management. Kræver @fresh_login_required fra flask-login, men gør egentlig ikke noget lige nu. Nice to have.

"""
login_manager sørger for at vi bruger flask-login. 
Det bruger vores app variabel, og at login vieweren bliver bruger vores <form> fra login.html
"""

class User(UserMixin): #Vi nedarver UserMixin objekterne for at kunne bruge is_authenticate osv.
    def __init__(self, username):
        self.id = username
        
bruger = User("")

tokens = ['cleartoken']


@auth.verify_token
def verify_token(token):
    if token in tokens:
        return(token)
    else:
        return None
    


@login_manager.user_loader
def load_user(user_id):
    return User(user_id)





@app.route("/") #@ = Decorator
def home():
    return render_template("home.html")






@app.route("/login", methods=['POST', 'GET'])
def login():
    if request.method == "GET":
        return render_template("login.html")
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        p = pam.pam()
        if p.authenticate(username, password, service='login', print_failure_messages=True):
            login_user(User(username))
            return redirect(url_for("home"))
        else:
            return render_template("login.html")

#DB connect
def db_connect():
    conn = psycopg2.connect(host='localhost',
                            database='lokaldb',
                            user='postgres',
                            password='voreskode') #Husk at ret
    return conn



@app.route("/data")
@login_required
def data():
    """
    Datasiden hvor vores målinger står.
    Er låst bag @login_required, 
    """
    conn = db_connect()
    cur = conn.cursor()
    cur.execute('SELECT id, co2_ppm, temperature, window_status, time FROM data ORDER BY time DESC LIMIT 50')
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("data.html", data=data)

@app.route("/api/seneste", methods= ['GET'])
@auth.login_required
def seneste_til_api():
    """
    Denne API har til formål at lave vores data fra lokaldb tilgængeligt i JSON format.
    """
    conn = db_connect()
    cur = conn.cursor()
    cur.execute('SELECT id, co2_ppm, temperature, window_status, time FROM data ORDER BY time DESC LIMIT 1')
    rows = cur.fetchall()
    columns = [col[0]for col in cur.description]
    data = [dict(zip(columns, row)) for row in rows]
    cur.close()
    conn.close()
    return data



@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))




if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=False, port=5000,) # SVEND tilføjede host="0.0.0.0"
