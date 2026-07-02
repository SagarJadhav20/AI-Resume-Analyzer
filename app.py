from flask import Flask, render_template, request
import os
import fitz
import re

from dotenv import load_dotenv
from analyzer import analyze_resume
from twilio.rest import Client

load_dotenv()

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- PDF TEXT EXTRACT ----------------
def extract_text_from_pdf(pdf_path):
    text = ""

    doc = fitz.open(pdf_path)

    for page in doc:
        text += page.get_text()

    doc.close()

    return text


# ---------------- PHONE NUMBER EXTRACT ----------------
def extract_phone_number(text):
    pattern = r'(\+91[\-\s]?)?[6-9]\d{9}'
    match = re.search(pattern, text)

    if match:
        number = match.group()

        if not number.startswith("+91"):
            number = "+91" + number

        return number

    return None


# ---------------- SEND SMS ----------------
def send_sms(phone, score):

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_number = os.getenv("TWILIO_PHONE_NUMBER")

    client = Client(account_sid, auth_token)

    if score >= 70:
        body = f"""
Congratulations!

Your Resume Score: {score}/100

You are selected for the next interview round.
"""
    else:
        body = f"""
Sorry!

Resume Score: {score}/100

You are not selected.

Please improve your Skills, Projects and Certifications and apply again.
"""

    message = client.messages.create(
        from_=twilio_number,
        body=body,
        to=phone
    )

    print(message.sid)


# -------------------------------------------------------------- HOME -------------------------------------------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


# ---------------- -----------------------------------UPLOAD -----------------------------------------------------------------------------
@app.route("/upload", methods=["POST"])
def upload():

    job_role = request.form["job_role"]

    resume = request.files["resume"]

    if resume.filename == "":
        return "No file selected"

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], resume.filename)
    resume.save(filepath)

    # PDF Text
    resume_text = extract_text_from_pdf(filepath)

    # Phone Number
    phone = extract_phone_number(resume_text)

    # Gemini Analysis
    analysis = analyze_resume(resume_text, job_role)

    # Resume Score
    score = int(analysis["resume_score"])

    # Send SMS
    if phone:
        send_sms(phone, score)
    else:
        print("Phone Number Not Found")

    return render_template("result.html", analysis=analysis)


if __name__ == "__main__":
    app.run(debug=True)