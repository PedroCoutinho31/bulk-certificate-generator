import csv
import os
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader

import qrcode

OUTPUT_DIR = "output"
CSV_FILE = "dados.csv"
LOGO_PATH = "assets/logo.png"  # opcional (pode não existir)

def gerar_qr_bytes(texto: str) -> BytesIO:
    qr = qrcode.QRCode(box_size=6, border=1)
    qr.add_data(texto)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def gerar_certificado(nome: str, curso: str, data: str, codigo: str):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = os.path.join(OUTPUT_DIR, f"certificado_{codigo}.pdf")

    c = canvas.Canvas(filename, pagesize=A4)
    w, h = A4

    # Fundo simples (borda)
    c.setLineWidth(2)
    c.rect(1.2*cm, 1.2*cm, w - 2.4*cm, h - 2.4*cm)

    # Logo (se existir)
    if os.path.exists(LOGO_PATH):
        c.drawImage(LOGO_PATH, 2*cm, h - 4*cm, width=3*cm, height=3*cm, mask="auto")

    # Título
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(w/2, h - 4*cm, "CERTIFICADO")

    # Texto principal
    c.setFont("Helvetica", 13)
    c.drawCentredString(w/2, h - 6*cm, "Certificamos que")

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(w/2, h - 7.4*cm, nome)

    c.setFont("Helvetica", 13)
    c.drawCentredString(w/2, h - 9*cm, "concluiu com êxito o curso")

    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(w/2, h - 10.3*cm, curso)

    c.setFont("Helvetica", 12)
    c.drawCentredString(w/2, h - 12*cm, f"Data: {data}   |   Código: {codigo}")

    # QR Code (aponta para uma verificação simples)
    link_verificacao = f"http://127.0.0.1:5000/verificar/{codigo}"
    qr_buf = gerar_qr_bytes(link_verificacao)
    c.drawImage(ImageReader(qr_buf), w - 5*cm, 2.2*cm, width=3.2*cm, height=3.2*cm, mask="auto")
    c.setFont("Helvetica", 8)
    c.drawRightString(w - 2*cm, 2.0*cm, "Verificação")

    # Assinatura
    c.line(4*cm, 4.2*cm, 12*cm, 4.2*cm)
    c.setFont("Helvetica", 11)
    c.drawString(4*cm, 3.6*cm, "Assinatura")

    c.showPage()
    c.save()
    return filename

def main():
    if not os.path.exists(CSV_FILE):
        print("Não achei o dados.csv")
        return

    gerados = 0
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            nome = row.get("nome", "").strip()
            curso = row.get("curso", "").strip()
            data = row.get("data", "").strip()
            codigo = row.get("codigo", "").strip()

            if not (nome and curso and data and codigo):
                print("Linha inválida no CSV, pulando:", row)
                continue

            gerar_certificado(nome, curso, data, codigo)
            gerados += 1

    print(f"Certificados gerados: {gerados}. Veja a pasta '{OUTPUT_DIR}'.")

if __name__ == "__main__":
    main()