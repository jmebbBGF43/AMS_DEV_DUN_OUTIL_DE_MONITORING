AMS - Système de Monitoring Centralisé (Linux)
📌 Présentation du projet
Ce projet a été développé dans le cadre du module AMS. Il s'agit d'une solution complète de monitoring permettant de collecter, centraliser et visualiser les performances (CPU, RAM, Disques, Utilisateurs) d'un parc de machines Linux.

Le système repose sur une architecture Agentless : une machine "Host" se connecte via SSH aux machines clientes pour exécuter des sondes, récupérer leurs métriques, les stocker dans une base de données SQLite3 unique et générer des rapports visuels.

🚀 Fonctionnalités
Collecte Multi-sources : Récupération des données via Python (psutil) et scripts Bash (df, who).

Centralisation : Stockage de toutes les métriques du parc dans une base de données unique (SQLite3).

Visualisation : Génération automatique de graphiques temporels (Pygal) pour chaque machine du parc.

Alerting : Détection de situations de crise (seuils critiques) et envoi d'e-mails d'alerte sécurisés (SMTP SSL).

Veille de Sécurité : Intégration du flux RSS du CERT-FR pour surveiller les dernières vulnérabilités.

🏗️ Architecture Technique
Langage : Python 3

Base de données : SQLite3 (avec gestion de l'historique tournant)

Communication : SSH (Authentification par clés RSA/ED25519)

Visualisation : Pygal (Rendus au format SVG)

Automatisation : Crontab Linux

🛠️ Installation et Mise en place
1. Prérequis
Sur la machine Host et les Clients :

Bash
sudo apt update
sudo apt install python3 python3-pip sysstat -y
pip install psutil pygal requests
2. Configuration du SSH sans mot de passe
Pour que le Host puisse interroger les machines en arrière-plan sans intervention humaine :

Sur le Host : ssh-keygen -t rsa -b 4096 (appuyez sur Entrée pour ignorer la passphrase).

Pour chaque Client : ssh-copy-id victor@IP_CLIENT.

Testez la connexion : ssh victor@IP_CLIENT 'hostname'. Si le nom s'affiche sans mot de passe, c'est configuré.

3. Configuration des variables d'environnement
Pour ne pas stocker vos mots de passe en clair dans le code, ajoutez vos identifiants e-mail à votre fichier ~/.bashrc sur le Host :

Bash
export SMTP_USER='votre_mail@univ-avignon.fr'
export SMTP_PASS='votre_mot_de_passe_ent'
N'oubliez pas de recharger avec source ~/.bashrc.

4. Automatisation avec Cron
Ajoutez les tâches suivantes à votre crontab (crontab -e) pour automatiser le cycle de vie du projet :

Bash
# Collecte et enregistrement en base de données toutes les minutes
* * * * * /usr/bin/python3 /home/victor/AMS/collecteurs/enregistreur.py >> /home/victor/AMS/collecteurs/logs.txt 2>&1

# Génération des graphiques toutes les heures
0 * * * * /usr/bin/python3 /home/victor/AMS/collecteurs/char.py >> /home/victor/AMS/collecteurs/logs.txt 2>&1

# Veille CERT-FR toutes les heures
0 * * * * /usr/bin/python3 /home/victor/AMS/collecteurs/cert.py >> /home/victor/AMS/collecteurs/logs.txt 2>&1

# Détection de crise toutes les 5 minutes
*/5 * * * * /usr/bin/python3 /home/victor/AMS/collecteurs/detection.py 2>&1
📊 Visualisation
Le module char.py génère des graphiques SVG pour chaque machine présente dans la base :

nom-machine_chart_systeme.svg : Évolution CPU, RAM et occupation des partitions.

nom-machine_chart_io.svg : Activité de lecture/écriture disque (Mo).

nom-machine_chart_user.svg : Nombre d'utilisateurs connectés.

🛡️ Gestion de crise
Le module detection.py surveille les seuils critiques (CPU > 95%, RAM > 95%, Disque > 97%).

Mécanisme de Lock : Pour éviter le spam, un fichier .lock est créé lors d'une alerte. Une seule alerte est envoyée par heure tant que le problème persiste.

Auto-résolution : Le verrou est levé automatiquement dès que les indicateurs repassent sous les seuils.

Auteur : Victor Estran

Promotion : L3 Informatique - Université d'Avignon
