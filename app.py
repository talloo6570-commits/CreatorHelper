from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <html>
    <body style="background:#151515;color:white;text-align:center;font-family:Arial;padding:100px;">
        <h1>Welcome to My Website!</h1>
        <p>Made with Python!</p>
        <button onclick="alert('Hello!')">Click Me</button>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(debug=True)