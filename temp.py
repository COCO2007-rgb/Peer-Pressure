from flask import render_template, request
def register_routes(app):

    @app.route("/")
    def login():
        return render_template("login.html")

    @app.route("/verify")
    def verify():
        role = request.args.get("role")
        return render_template("age-verification.html", role=role)

    # Add verify child routes
    @app.route("/verify/child")
    def verify_child():
        return render_template("child.html")

    @app.route("/verify/teen")
    def verify_teen():
        return render_template("teen.html")

    @app.route("/verify/adult")
    def verify_adult():
        return render_template("adult.html")

    @app.route("/verify/adultplus")
    def verify_adultplus():
        return render_template("adultplus.html")
    # ======= NEW ROUTE TO SAVE USER =======
    @app.route("/save_user", methods=["POST"])
    def save_user():
        try:
            data = request.get_json()
            # save_user_to_db should return True if saved successfully
            success = save_user_to_db(
                fname=data["fname"],
                lname=data["lname"],
                age=data["age"],
                gender=data["gender"],
                mobile=data["mobile"],
                email=data["email"],
                role=data["role"]
            )
            return jsonify({"success": success})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})