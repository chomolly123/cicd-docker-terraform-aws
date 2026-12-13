import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    version = os.getenv("APP_VERSION", "v1.0.0")
    return f"""
    <html>
      <body style="font-family: Arial, sans-serif; text-align: center; margin-top: 80px;">
        <h1>🚀 Automated CI/CD Pipeline v2 - Live Update!</h1>
        <p>Deployed automatically via <b>GitHub Actions + Amazon ECR + EC2</b></p>
        <p style="font-size: 20px;">Current Version: <b style="color: #0073bb;">{version}</b></p>
      </body>
    </html>
    """

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
