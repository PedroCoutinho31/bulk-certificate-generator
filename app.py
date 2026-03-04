from flask import Flask, render_template_string
import csv

app = Flask(__name__)

CSV_FILE = "dados.csv"

def buscar_certificado(codigo):
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["codigo"] == codigo:
                return row
    return None

@app.route("/verificar/<codigo>")
def verificar(codigo):
    cert = buscar_certificado(codigo)

    if cert:
        return render_template_string("""
        <html>
            <head>
                <title>Verificação de Certificado</title>
            </head>
            <body style="font-family: Arial; text-align:center; margin-top:50px;">
                <h1 style="color:green;">Certificado Válido</h1>
                <p><strong>Nome:</strong> {{nome}}</p>
                <p><strong>Curso:</strong> {{curso}}</p>
                <p><strong>Data:</strong> {{data}}</p>
                <p><strong>Código:</strong> {{codigo}}</p>
            </body>
        </html>
        """,
        nome=cert["nome"],
        curso=cert["curso"],
        data=cert["data"],
        codigo=codigo)
    else:
        return """
        <h1 style='color:red; text-align:center; margin-top:50px;'>
        Certificado não encontrado
        </h1>
        """, 404

if __name__ == "__main__":
    app.run(debug=True)