#lit le fichier ligne par ligne et envoie chaque ligne dans Kafka
import sys
import time
from kafka import KafkaProducer

TOPIC = "transactions_csv"

if len(sys.argv) > 1:
    fichier = sys.argv[1]
else:
    fichier = "data/transactions.csv"

producer = KafkaProducer(bootstrap_servers="localhost:9092")

f = open(fichier, "r")
lignes = f.readlines()
f.close()

#la premiere ligne est l'en-tete
for ligne in lignes[1:]:
    ligne = ligne.strip()
    if ligne == "":
        continue

    colonnes = ligne.split(",")
    if len(colonnes) > 1:
        cle = colonnes[1]
    else:
        cle = None

    if cle is not None:
        producer.send(TOPIC, key=cle.encode("utf-8"), value=ligne.encode("utf-8"))
    else:
        producer.send(TOPIC, value=ligne.encode("utf-8"))

    print("Envoye :", ligne)
    time.sleep(0.5) 

producer.flush()
producer.close()
print("Fin de l'envoi")
