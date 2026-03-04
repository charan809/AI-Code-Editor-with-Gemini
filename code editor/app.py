from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3
import subprocess
import tempfile
import os
from dotenv import load_dotenv
from google import genai   # ✅ NEW SDK

# Load environment variables
load_dotenv()

# Create Gemini Client (NEW WAY)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)
app.secret_key = "secret123"

# ================= DATABASE INIT =================
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT)
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS codes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        code TEXT,
        language TEXT)
    """)

    conn.commit()
    conn.close()

init_db()

# ================= HOME =================
@app.route("/")
def home():
    if "user" in session:
        return redirect("/editor")
    return redirect("/login")

# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("INSERT INTO users(username,password) VALUES(?,?)",
                  (username, password))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))

        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/editor")

    return render_template("login.html")

# ================= EDITOR =================
@app.route("/editor")
def editor():
    if "user" not in session:
        return redirect("/login")

    return render_template("editor.html", username=session["user"])

# ================= RUN CODE =================
@app.route("/run", methods=["POST"])
def run_code():

    code = request.json["code"]
    language = request.json["language"]

    ext = ".py"
    if language == "javascript":
        ext = ".js"

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext, mode="w") as f:
        f.write(code)
        filename = f.name

    output = ""

    try:
        if language == "python":
            result = subprocess.run(
                ["python", filename],
                capture_output=True,
                text=True
            )
            output = result.stdout + result.stderr

        elif language == "javascript":
            result = subprocess.run(
                ["node", filename],
                capture_output=True,
                text=True
            )
            output = result.stdout + result.stderr

    except Exception as e:
        output = str(e)

    return jsonify({"output": output})

# ================= SAVE CODE =================
@app.route("/save", methods=["POST"])
def save():

    if "user" not in session:
        return jsonify({"error": "Not logged in"})

    code = request.json["code"]
    language = request.json["language"]
    username = session["user"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("INSERT INTO codes(username,code,language) VALUES(?,?,?)",
              (username, code, language))

    conn.commit()
    conn.close()

    return jsonify({"status": "saved"})

# ================= GEMINI AI ANALYSIS (UPDATED) =================
@app.route("/ai", methods=["POST"])
def ai():

    code = request.json["code"]

    prompt = f"""
    Analyze this code and provide:
    - Errors (if any)
    - Improvements
    - Best practices
    - Performance suggestions

    Code:
    {code}
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",   # ✅ Stable working model
            contents=prompt
        )

        result = response.text

    except Exception as e:
        result = str(e)

    return jsonify({
        "result": result
    })

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ================= RUN SERVER =================
if __name__ == "__main__":
    app.run(debug=True)