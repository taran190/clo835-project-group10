from flask import Flask, render_template, render_template_string, request
import os
import pymysql
import logging

app = Flask(__name__)

# ----------------------------
# Config from Environment
# ----------------------------

COLOR = os.environ.get("APP_COLOR", "#20232a")
DB_HOST = os.environ.get("DBHOST", "mysql")
DB_USER = os.environ.get("DBUSER", "root")
DB_PWD  = os.environ.get("DBPWD", "password")
DB_NAME = os.environ.get("DATABASE", "employees")

BG_IMAGE_URL = os.environ.get(
    "BG_IMAGE_URL",
    "https://project2-group10-images.s3.us-east-1.amazonaws.com/image1.jpg"
)
STUDENT_NAME = os.environ.get("STUDENT_NAME", "Taranjeet, Kriti")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.info(f"[STARTUP] Using background image URL: {BG_IMAGE_URL}")


# ----------------------------
# DB Helpers
# ----------------------------

def get_db_connection(db_name=DB_NAME):
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PWD,
        database=db_name,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=5,
    )


def get_db_status():
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PWD,
            connect_timeout=3,
        )
        conn.close()
        return "db-ok"
    except Exception as e:
        logger.warning(f"[DB] Connection failed: {e}")
        return "db-fail"


# ----------------------------
# Main Page Template (string)
# ----------------------------

PAGE_TEMPLATE = """
<!DOCTYPE html>
<html>
  <head>
    <title>CLO835 Final Project - {{ student_name }}</title>
    <meta charset="utf-8" />
  </head>
  <body style="margin:0;padding:0;background: {{ color }};">
    <div style="
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: white;
      text-shadow: 0 0 6px rgba(0,0,0,0.8);
      background-image: url('{{ bg_url }}');
      background-size: cover;
      background-position: center;
    ">
      <h1>CLO835 Final Project</h1>
      <h2>Student: {{ student_name }}</h2>
      <p>Background image loaded from: <code>{{ bg_url }}</code></p>
      <p>Database status: <strong>{{ db_status }}</strong></p>

      <p>
        <a href="/about" style="color: #fff;">About</a> |
        <a href="/addemp" style="color: #fff;">Add Employee</a> |
        <a href="/getemp" style="color: #fff;">Get Employee</a>
      </p>
    </div>
  </body>
</html>
"""


# ----------------------------
# Routes
# ----------------------------

@app.route("/")
def index():
    db_status = get_db_status()
    logger.info(f"[REQUEST] Background image URL: {BG_IMAGE_URL}")
    return render_template_string(
        PAGE_TEMPLATE,
        student_name=STUDENT_NAME,
        bg_url=BG_IMAGE_URL,
        db_status=db_status,
        color=COLOR,
    )

@app.route("/home")
def home():
    # Reuse the same logic as the index route
    return index()



@app.route("/about")
def about():
    # uses your existing templates/about.html
    return render_template("about.html", color=COLOR, name=STUDENT_NAME)


@app.route("/addemp", methods=["GET", "POST"])
def add_employee():
    # GET → show the form (your addemp.html)
    if request.method == "GET":
        return render_template("addemp.html", color=COLOR)

    # POST → insert into DB and show addempoutput.html
    emp_id = request.form.get("emp_id")
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    primary_skill = request.form.get("primary_skill")
    location = request.form.get("location")

    logger.info(
        f"[ADD_EMP] Received: id={emp_id}, first_name={first_name}, "
        f"last_name={last_name}, skill={primary_skill}, location={location}"
    )

    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            sql = """
                INSERT INTO employees (id, first_name, last_name, primary_skill, location)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.execute(sql, (emp_id, first_name, last_name, primary_skill, location))
        conn.commit()
        conn.close()

        full_name = f"{first_name} {last_name}"
        # uses your addempoutput.html
        return render_template(
            "addempoutput.html",
            color=COLOR,
            name=full_name,
        )
    except Exception as e:
        logger.exception(f"[ADD_EMP] Error inserting employee: {e}")
        return f"Error adding employee: {e}", 500


@app.route("/getemp", methods=["GET"])
def getemp_page():
    # just show your getup.html form
    return render_template("getup.html", color=COLOR)


@app.route("/fetchdata", methods=["POST"])
def fetch_data():
    emp_id = request.form.get("emp_id")
    logger.info(f"[FETCH_EMP] Looking up employee id={emp_id}")

    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            sql = "SELECT * FROM employees WHERE id = %s"
            cur.execute(sql, (emp_id,))
            row = cur.fetchone()
        conn.close()

        if not row:
            return f"No employee found with ID {emp_id}", 404

        # uses your getempoutput.html
        return render_template(
            "getempoutput.html",
            color=COLOR,
            id=row["id"],
            fname=row["first_name"],
            lname=row["last_name"],
            interest=row["primary_skill"],
            location=row["location"],
        )
    except Exception as e:
        logger.exception(f"[FETCH_EMP] Error fetching employee: {e}")
        return f"Error fetching employee: {e}", 500


@app.route("/health")
def health():
    return "ok", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=81)
