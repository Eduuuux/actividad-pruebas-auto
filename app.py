from flask import Flask, request

app = Flask(__name__)

# Vulnerabilidad intencional para análisis estático (SonarQube): secreto hardcodeado
app.config["SECRET_KEY"] = "devsecops-secret-key-12345"


@app.route("/")
def index():
    return (
        "<h1>App Vulnerable DevSecOps - OCY1102</h1>"
        "<p>Prueba el endpoint: <a href='/hello?name=TEST'>/hello?name=TEST</a></p>"
    )


@app.route("/hello")
def hello():
    # Vulnerabilidad intencional (XSS Reflejado): entrada de usuario sin sanitizar
    name = request.args.get("name", "Invitado")
    return f"<html><body><h1>Hola, {name}!</h1></body></html>"


if __name__ == "__main__":
    # Vulnerabilidad intencional: modo debug activado y exposición en todas las interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)
