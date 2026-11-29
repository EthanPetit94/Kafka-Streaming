# Notes — CSV Lab

## Run the lab

```bash
docker compose -f docker_compose.yml up -d
docker exec kafka-lab kafka-topics --bootstrap-server localhost:9092 --create --topic transactions_csv --partitions 3 --replication-factor 1
cd csv_lab
python producer_csv.py data/transactions.csv
python consumer_csv.py groupe-csv-1
```

## Topic choice

- Name: `transactions_csv`
- 3 partitions: enough to test multiple consumers in the same group.
- Key = `user_id`: transactions from the same user always go to the same partition, so they stay in order.

## Observations

- **Offsets/replay**: if you restart the consumer with the same group, it resumes from where it left off. With a new group name, it rereads everything from the beginning (`auto_offset_reset="earliest"`).
- **Consumer groups**: with 2 or 3 consumers in the same group, partitions are distributed among them, and each message is read only once. With more consumers than partitions, some receive nothing.
- **Order**: order is only guaranteed within a partition. With 3 partitions, the consumer does not display transactions in `transaction_id` order.
- **Dirty data**: Kafka accepts all lines without flinching (empty amount, `abc` as user_id, invalid date, duplicate of transaction 2, incomplete line `13,109`). Kafka only stores bytes, it doesn't validate anything.

## Questions

- Kafka doesn't care about the CSV structure because to it, a message is just a sequence of bytes.
- CSV issues: no types, no field names in the message, a comma in a value breaks everything, if the column order changes the consumer reads nonsense.
- Offsets let you know where you are, resume after a crash, and reread data.