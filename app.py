from flask import Flask, render_template, url_for, request, redirect, current_app
from apiflask import APIFlask, Schema, HTTPTokenAuth, abort
import pam 
import os #SVEND
from flask_login import UserMixin, LoginManager, login_required, logout_user, login_user 
from authlib.jose import jwt, JoseError
import secrets
import psycopg2



app = Flask(__name__)
app.config['SECRET_KEY'] = "kachong" #Dette skal ligges i en secret fil.
#app.config['SECRET_KEY'] = secrets.token_bytes(32) #Simpel secretkey generation.
auth = HTTPTokenAuth(scheme="Bearer")


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

#login_manager.session_protection = "strong"
login_manager.session_protection = "basic"

"""
login_manager sørger for at vi bruger flask-login. 
Det bruger vores app variabel, og at login vieweren bliver bruger vores <form> fra login.html
"""

class User(UserMixin): #Vi nedarver UserMixin objekterne for at kunne bruge is_authenticate osv.
    def __init__(self, username):
        self.id = username
        
bruger = User("")




def get_token(self):
    '''
    Oprettelse af bearer token
    Header: 
            typ: Hvilken type token vi laver, JWT
            alg: Hvilken hashing algoritme vi bruger, SHA-256
    Payload:
            Bruges til bl.a. til at definere userdata og token experation.
    '''

    header = {"typ" : "JWT", "alg" : "HS256"}
    payload = {"id" : self.id}
    return jwt.encode(header, payload, current_app.config["SECRET_KEY".decode]())

@auth.verify_token
def verify_token(token : str) -> User | None:
    try:
        data = jwt.decode
        token.encode = ("ascii")
        #current_app.config = ["SECRET_KEY"]
        
    except JoseError: #Hvis noget går galt med webtoken
        return None
    except IndexError:
        return None
    return User
         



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
                            password='kode') #Husk at ret
    return conn


"""
Datasiden hvor vores målinger står.
Er låst bag @login_required, 
"""
@app.route("/data")
@login_required
def data():
    conn = db_connect()
    cur = conn.cursor()
    cur.execute('SELECT id, co2_ppm, temperature, window_status, time FROM data ORDER BY time DESC LIMIT 50')
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("data.html", data=data)


##SVEND
@app.route("/api/data", methods=["POST"])
def receive_data():
	data= request.get_json()
	print("Data modtaget", data)
	return {"status": "received"}, 200
##SVEND









@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))




if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=False, port=5000,) # SVEND tilføjede host="0.0.0.0"
