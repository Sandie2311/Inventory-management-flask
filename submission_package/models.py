import sqlite3


def init_db():
    """Create the database and required tables if they do not exist."""
    conn = sqlite3.connect("inventory.db")
    c = conn.cursor()

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS Product (
            product_id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS Location (
            location_id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
        """
    )

    c.execute(
        """
        CREATE TABLE IF NOT EXISTS ProductMovement (
            movement_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            from_location TEXT,
            to_location TEXT,
            product_id TEXT NOT NULL,
            qty INTEGER NOT NULL,
            FOREIGN KEY (from_location) REFERENCES Location(location_id),
            FOREIGN KEY (to_location) REFERENCES Location(location_id),
            FOREIGN KEY (product_id) REFERENCES Product(product_id)
        )
        """
    )

    conn.commit()
    conn.close()


def get_db_connection():
    """Return a sqlite3 connection with rows as sqlite3.Row."""
    conn = sqlite3.connect("inventory.db")
    conn.row_factory = sqlite3.Row
    return conn
