from flask import Flask

app = Flask(__name__)


@app.get("/")
def inicio():
    return "Hola mundo desde Docker"


@app.get("/hola")
def hola():
    return "Chao"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
