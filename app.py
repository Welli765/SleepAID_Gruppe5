from flask import Flask, render_template, url_for, request, redirect, flash 
import pam 
import os #SVEND
from flask_login import UserMixin, LoginManager, login_required, logout_user, login_user 



app = Flask(__name__)
app.config['SECRET_KEY'] = "kachong" #Dette skal ligges i en secret fil.


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


"""
login_manager sørger for at vi bruger flask-login 
Det bruger vores app variabel, og at login vieweren bliver bruger vores form fra login.html
"""



#login_manager.session_protection = "strong"
#login_manager.session_protection = "basic"



class User(UserMixin): #Vi nedarver UserMixin objekterne for at kunne bruge is_authenticate osv.
    def __init__(self, username):
        self.id = username




@login_manager.user_loader
def load_user(user_id):
    return User(user_id)



bruger = User("")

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
        print(p.code)
        print(p.reason)
        if p.authenticate(username, password, service='login', print_failure_messages=True):
            login_user(User(username))
            return redirect(url_for("home"))
        else:
            return render_template("login.html")




@app.route("/data")
@login_required
def data():
    if bruger.is_authenticated == True:
        return render_template("data.html")
    else:
        flash("Mangler login.")
        return redirect(url_for("login"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))

##SVEND
@app.route("/api/data", methods=["POST"])
def receive_data():
	data= request.get_json()
	print("Data modtaget", data)
	return {"status": "received"}, 200
##SVEND


if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=False, port=5000,) # SVEND tilføjede host="0.0.0.0"
