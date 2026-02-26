from flask import Flask, render_template_string, request
import pickle
import re

app = Flask(__name__)

model = pickle.load(open('phishing.pkl', 'rb'))
vectorizer = pickle.load(open('vectorizer.pkl', 'rb'))

history = []

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Cyber Phishing Detector</title>

<style>
body {
    background: black;
    color: #00ff9c;
    font-family: "Courier New", monospace;
    text-align: center;
}

.container {
    margin-top: 40px;
}

.card {
    border: 2px solid #00ff9c;
    padding: 25px;
    width: 450px;
    margin: auto;
    border-radius: 10px;
    box-shadow: 0 0 20px #00ff9c;
}

input {
    background: black;
    color: #00ff9c;
    border: 1px solid #00ff9c;
    padding: 12px;
    width: 90%;
    border-radius: 5px;
    font-family: inherit;
}

button {
    background: black;
    color: #00ff9c;
    border: 1px solid #00ff9c;
    padding: 10px 20px;
    margin: 8px;
    cursor: pointer;
    transition: 0.3s;
}

button:hover {
    background: #00ff9c;
    color: black;
    box-shadow: 0 0 10px #00ff9c;
}

.loader {
    border: 4px solid black;
    border-top: 4px solid #00ff9c;
    border-radius: 50%;
    width: 35px;
    height: 35px;
    animation: spin 1s linear infinite;
    margin: auto;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.result {
    margin-top: 15px;
    padding: 10px;
    border: 1px solid #00ff9c;
}

.history-box {
    display: none;
    margin-top: 15px;
    text-align: left;
}

.footer {
    margin-top: 30px;
}

a {
    color: #00ff9c;
    text-decoration: none;
}

</style>

<script>
function showLoader() {
    document.getElementById("loader").style.display = "block";
}

function toggleHistory() {
    var box = document.getElementById("historyBox");
    if (box.style.display === "none") {
        box.style.display = "block";
    } else {
        box.style.display = "none";
    }
}
</script>

</head>

<body>

<div class="container">

<div class="card">

<h2>⚡ CYBER PHISHING DETECTOR ⚡</h2>

<form method="POST" onsubmit="showLoader()">
<input type="text" name="url" placeholder="Enter URL..." required>
<br><br>
<button type="submit">SCAN</button>
</form>

<div id="loader" style="display:none;">
<div class="loader"></div>
<p>Scanning...</p>
</div>

{% if prediction %}
<div class="result">
{{ prediction }} <br>
Confidence: {{ confidence }}%
</div>
{% endif %}

<button onclick="toggleHistory()">History</button>

<div id="historyBox" class="history-box">
<h4>Recent Scans</h4>
<ul>
{% for item in history %}
<li>{{ item }}</li>
{% endfor %}
</ul>
</div>

<div class="footer">

<p>Developed by Aryan Singh</p>

<a href="https://github.com/aryansingh0710" target="_blank">
<button>GitHub</button>
</a>

<a href="https://www.linkedin.com/in/aryan-singh-ba6000252" target="_blank">
<button>LinkedIn</button>
</a>

<a href="mailto:itsaryan0710@gmail.com">
<button>Email</button>
</a>

</div>

</div>
</div>

</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():

    prediction = ""
    confidence = 0

    if request.method == "POST":
        url = request.form.get("url")

        cleaned_url = re.sub(r'^https?://(www\.)?', '', url)
        vector_input = vectorizer.transform([cleaned_url])

        result = model.predict(vector_input)[0]

        try:
            prob = model.predict_proba(vector_input)[0]
            confidence = round(max(prob) * 100, 2)
        except:
            confidence = 95

        if result == "bad":
            prediction = "⚠️ PHISHING WEBSITE DETECTED"
        else:
            prediction = "✅ LEGITIMATE WEBSITE"

        history.append(f"{url} → {prediction}")

    return render_template_string(
        HTML,
        prediction=prediction,
        confidence=confidence,
        history=history[-5:]
    )


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)