from smtplib import SMTP, SMTP_SSL
from datetime import datetime, timedelta
import smtplib
import os
from email.message import EmailMessage


def envoyer_alerte(sujet, corps):
    USER = os.getenv('SMTP_USER')
    PASS = os.getenv('SMTP_PASS')
    SMTP_SERVER = "partage.univ-avignon.fr"
    SMTP_PORT = 465
    DEST_EMAIL = "vic.estran@gmail.com"

    msg = EmailMessage()
    msg.set_content(corps)
    msg['Subject'] = sujet
    msg['From'] = USER
    msg['To'] = DEST_EMAIL

    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout = 10) as server:
            server.login(USER, PASS)
            server.sendmail(USER, DEST_EMAIL, msg.as_string())
            print("E-mail d'alerte envoyé avec succè")
    except Exception as e:
        print(f"Erreur lors de l'envoi du mail : {e}")


def envoyer_alerte_template(situation, date_heure):
    with open("template_mail.txt", "r") as f:
        template = f.read()
    corps = template.format(details=situation, date=date_heure)
    envoyer_alerte("ALERTE CRITIQUE", corps)

def envoyer_alerte_template_cert(titre, lien, date_pub):
    with open("template_mail_cert.txt", "r") as f:
        template = f.read()
    corps = template.format(title=titre, link=lien, date=date_pub)
    envoyer_alerte("ALERTE CERT", corps)

if __name__ == "__main__":
    #envoyer_alerte("ALERTE CRITIQUE", "test")
    date = datetime.now()
    date_1 = date + timedelta(hours=1)
    date = date_1.strftime("%Y-%m-%d %H:%M:%S")
    envoyer_alerte_template("CPU OVER USED", date)