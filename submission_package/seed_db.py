from models import init_db, get_db_connection
import uuid
import datetime


def seed():
    init_db()
    conn = get_db_connection()
    cur = conn.cursor()

    # Sample products
    products = [
        ("P001", "Widget A"),
        ("P002", "Widget B"),
    ]
    cur.executemany("INSERT OR IGNORE INTO Product (product_id, name) VALUES (?, ?)", products)

    # Sample locations
    locations = [
        ("L001", "Warehouse 1"),
        ("L002", "Store 1"),
    ]
    cur.executemany("INSERT OR IGNORE INTO Location (location_id, name) VALUES (?, ?)", locations)

    # Sample movement: move 10 of P001 from L001 to L002
    movement_id = str(uuid.uuid4())
    timestamp = datetime.datetime.utcnow().isoformat()
    movement = (movement_id, timestamp, "L001", "L002", "P001", 10)
    cur.execute(
        "INSERT OR IGNORE INTO ProductMovement (movement_id, timestamp, from_location, to_location, product_id, qty) VALUES (?, ?, ?, ?, ?, ?)",
        movement,
    )

    conn.commit()
    conn.close()
    print("Seed complete: inserted sample products, locations and one movement.")


if __name__ == '__main__':
    seed()
