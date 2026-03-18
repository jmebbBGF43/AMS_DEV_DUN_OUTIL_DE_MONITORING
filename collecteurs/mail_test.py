#!/usr/bin/python3

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

USER = os.getenv('SMTP_USER')
PASS = os.getenv('SMTP_PASS')


def send_alert(crises, log=print):
    if not crises:
        log("[emailSender] Aucune crise — pas d'e-mail envoyé.")
        return

    USER = "GTFO"
    PASS = "GTFO"
    smtp_host = "partage.GTFO-avignon.fr"
    smtp_port = 000
    from_addr = "GTFO"
    to_addr   = "GTFO"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"[MONITORING] {len(crises)} alerte(s) détectée(s)"
    msg["From"]    = from_addr
    msg["To"]      = to_addr
    msg.attach(MIMEText("test", "plain", "utf-8"))

    log(f"[emailSender] Tentative envoi → {to_addr} via {smtp_host}:{smtp_port}")
    try:
        with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10) as server:
            log(f"USER : {USER} | PASS : {PASS}")
            if USER and PASS:
                server.login(from_addr, PASS)
                log("ok")
            server.sendmail(from_addr, [to_addr], msg.as_string())
        log(f"[emailSender] E-mail envoyé à {to_addr} ({len(crises)} alerte(s)).")
    except ConnectionRefusedError:
        log(f"[emailSender] Connexion refusée par {smtp_host}:{smtp_port}.")
    except smtplib.SMTPException as e:
        log(f"[emailSender] Erreur SMTP : {e}")
    except OSError as e:
        log(f"[emailSender] Erreur réseau : {e}")


if __name__ == "__main__":
    send_alert("test")