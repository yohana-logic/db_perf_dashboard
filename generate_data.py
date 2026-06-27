import csv
import os
import random
import string

TOTAL_RECORDS = 5_000_000
CHUNK_SIZE = 100_000
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"]
domains = ["gmail.com", "yahoo.com", "outlook.com", "example.com", "mail.com"]

def random_name():
    first = random.choice(string.ascii_uppercase) + ''.join(random.choices(string.ascii_lowercase, k=random.randint(3, 7)))
    last = random.choice(string.ascii_uppercase) + ''.join(random.choices(string.ascii_lowercase, k=random.randint(4, 9)))
    return f"{first} {last}"

def generate_chunk(start_id, count):
    rows = []
    for i in range(count):
        uid = start_id + i
        name = random_name()
        email = f"user{uid}@{random.choice(domains)}"
        age = random.randint(18, 90)
        city = random.choice(cities)
        rows.append([name, email, age, city])
    return rows

def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    part = 0
    for offset in range(0, TOTAL_RECORDS, CHUNK_SIZE):
        chunk_size = min(CHUNK_SIZE, TOTAL_RECORDS - offset)
        part += 1
        filepath = os.path.join(DATA_DIR, f"part_{part}.csv")
        print(f"Generating {filepath} ({chunk_size} records)...")
        rows = generate_chunk(offset, chunk_size)
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "email", "age", "city"])
            writer.writerows(rows)
        print(f"  Done -> {filepath}")
    print(f"Generated {part} files in {DATA_DIR}")

if __name__ == "__main__":
    main()
