import smtplib
import os
from email.message import EmailMessage

def envoyer_alerte(sujet, corps):
    USER = os.getenv('SMTP_USER')
    PASS = os.getenv('SMTP_PASS')
    SMTP_SERVER = "smtp.univ-avignon.fr"
    SMTP_PORT = 587
    DEST_EMAIL = "vic.estran@gmail.com"
    print(PASS)

    msg = EmailMessage()
    msg.set_content(corps)
    msg['Subject'] = sujet
    msg['From'] = "victor.estran@alumni.univ-avignon.fr"
    msg['To'] = DEST_EMAIL

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            #server.starttls()
            server.login(USER, PASS)
            server.send_message(msg)
            print("E-mail d'alerte envoyé avec succès.")
    except Exception as e:
        print(f"Erreur lors de l'envoi du mail : {e}")


def envoyer_alerte_template(situation, date_heure):
    with open("template_mail.txt", "r") as f:
        template = f.read()
    corps = template.format(details=situation, date=date_heure)
    envoyer_alerte("ALERTE CRITIQUE", corps)


if __name__ == "__main__":
    envoyer_alerte_template("CPU OVER USED", "03/13 15h35")