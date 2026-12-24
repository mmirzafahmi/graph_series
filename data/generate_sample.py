"""Write the small sample used in episode 1. Same seed, same files, every time.

Every person, device and order here is invented.
Usage: python data/generate_sample.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
OUT = Path(__file__).parent / "sample"
N_CUSTOMERS = 1_000
N_ORDERS = 6_000
N_STORES = 12

FIRST = """Ayu Budi Citra Dimas Eka Fajar Gita Hendra Indah Joko Kartika Lukman Maya Nanda
Oki Putri Rizky Sari Tono Utami Vina Wahyu Yanti Zaki Agus Bella Candra Dewi Edo Farah
Gilang Hana Irfan Jihan Kevin Laras Mega Nico Olivia Panji""".split()
LAST = """Pratiwi Santoso Wijaya Lestari Saputra Kusuma Hidayat Nugroho Permata Siregar
Halim Setiawan Rahma Gunawan Maharani Firmansyah Utomo Anggraini Hartono Safitri
Prasetyo Wulandari Surya Handayani Ramadhan Iskandar Puspita""".split()

# A planted network, so every reader sees the same answer.
# Ayu (C0001) brings in 4 people, they bring in 7, and those bring in 9.
PLANTED = {
    2: 1, 3: 1, 4: 1, 5: 1,
    6: 2, 7: 2, 8: 3, 9: 3, 10: 3, 11: 4, 12: 5,
    13: 6, 14: 6, 15: 7, 16: 8, 17: 8, 18: 9, 19: 11, 20: 11, 21: 12,
    22: 13, 23: 13, 24: 16, 25: 18, 26: 19,      # fourth step
    27: 22, 28: 24, 29: 24,                      # fifth step
    31: 30, 32: 30,                              # Bima's separate branch
}
SHARED_DEVICE = (16, 31)   # one phone, two accounts: the hidden link
NAMED = {1: "Ayu Pratiwi", 30: "Bima Santoso"}


def write(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    cid = "C{:04d}".format
    start = date(2026, 1, 1)

    names = [f"{f} {l}" for f in FIRST for l in LAST if f"{f} {l}" not in NAMED.values()]
    rng.shuffle(names)
    name = {i: NAMED.get(i) or names.pop() for i in range(1, N_CUSTOMERS + 1)}

    # Signup order follows the customer number, so nobody is referred by someone newer.
    signup = {i: start + timedelta(days=(i - 1) * 180 // N_CUSTOMERS)
              for i in range(1, N_CUSTOMERS + 1)}
    write("customers.csv", ["customer_id", "name", "signup_date"],
          [(cid(i), name[i], signup[i]) for i in name])

    # Each customer has at most one referrer. The planted network stays closed.
    referrer = dict(PLANTED)
    for i in range(34, N_CUSTOMERS + 1):
        if rng.random() < 0.6:
            referrer[i] = rng.randint(33, i - 1)
    write("referrals.csv", ["referrer_id", "referred_id", "referred_on"],
          [(cid(r), cid(c), signup[c]) for c, r in sorted(referrer.items())])

    # One phone each, plus the shared one and a few ordinary family phones.
    uses = [(cid(i), f"D{i:04d}") for i in range(1, N_CUSTOMERS + 1)]
    uses.append((cid(SHARED_DEVICE[1]), f"D{SHARED_DEVICE[0]:04d}"))
    for i in rng.sample(range(34, N_CUSTOMERS), 40):
        uses.append((cid(i), f"D{i + 1:04d}"))
    write("customer_devices.csv", ["customer_id", "device_id"], uses)

    orders = []
    for n in range(1, N_ORDERS + 1):
        c = rng.randint(1, N_CUSTOMERS)
        day = signup[c] + timedelta(days=rng.randint(0, (date(2026, 6, 30) - signup[c]).days))
        orders.append((f"O{n:05d}", cid(c), f"S{rng.randint(1, N_STORES):02d}", day,
                       rng.randrange(18_000, 95_000, 1_000)))
    write("orders.csv", ["order_id", "customer_id", "store_id", "order_date", "total"], orders)

    print(f"{len(name)} customers, {len(referrer)} referrals, "
          f"{len(uses)} device links, {len(orders)} orders -> {OUT}")


if __name__ == "__main__":
    main()
