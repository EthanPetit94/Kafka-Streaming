# Notes — JSON Lab

## Run the lab

```bash
docker exec kafka-lab kafka-topics --bootstrap-server localhost:9092 --create --topic transactions_raw --partitions 3 --replication-factor 1
docker exec kafka-lab kafka-topics --bootstrap-server localhost:9092 --create --topic transactions_clean --partitions 3 --replication-factor 1
docker exec kafka-lab kafka-topics --bootstrap-server localhost:9092 --create --topic transactions_errors --partitions 3 --replication-factor 1
cd json_lab
python consumer_json.py groupe-json-1
python producer_json.py ../csv_lab/data/transactions_dirty.csv
```

To view the contents of the filtered topics:

```bash
docker exec kafka-lab kafka-console-consumer --bootstrap-server localhost:9092 --topic transactions_errors --from-beginning
```

If a value cannot be converted, the producer sets `null` instead of crashing. If the line does not have 4 columns, it sends `{"raw_line": "..."}` to keep the original line.

## Topics

- `transactions_raw`: everything coming out of the producer (raw events)
- `transactions_clean`: valid events (populated by the consumer)
- `transactions_errors`: rejected events, with an `error` field giving the reason

## Results with dirty data

On `transactions_dirty.csv`, the consumer rejects:
- transaction 3: empty amount
- transaction 4: `user_id` `abc`
- transaction 6: date `not-a-date`
- transaction 9: amount `seven`
- transaction 2 (2nd time): duplicate
- transaction 11: empty timestamp
- transaction 12: date in `2024/01/01` format
- line `13,109`: incorrect number of columns

Note: duplicates are detected in memory, so only while the consumer is running.

## Schema evolution

- `python producer_json.py ../csv_lab/data/transactions.csv 2`: adds a `currency` field. The consumer keeps working because it reads fields with `.get()` and defaults to `EUR` for older messages.
- `python producer_json.py ../csv_lab/data/transactions.csv 3`: removes `timestamp`. All events go to `transactions_errors` → removing a required field breaks consumers.

Conclusion: adding an optional field is safe, removing one is not.

## Replay

- Restarting the consumer with a new group (`python consumer_json.py groupe-json-2`) reads the entire history of `transactions_raw`.
- You can also reset a group's offsets to zero (with the consumer stopped):

```bash
docker exec kafka-lab kafka-consumer-groups --bootstrap-server localhost:9092 --group groupe-json-1 --topic transactions_raw --reset-offsets --to-earliest --execute
```

This lets you fix the validation code and then reprocess past events.

## Questions

1)  JSON is better than CSV because each message contains field names and types (number, text, null). You can add a field without breaking column order.
2) The problem with schema evolution: producers and consumers are not updated at the same time, so a consumer can receive messages from an older or newer version.
3) Kafka serves as a source of truth because it keeps events in order and for a certain period of time: you can always reread them to rebuild state or fix an error.