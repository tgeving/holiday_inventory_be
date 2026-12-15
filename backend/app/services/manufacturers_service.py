import psycopg
from backend.app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "manufacturer_name": "manufacturer_name",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


def get_all_manufacturers(
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory manufacturers with optional searching, sorting, and pagination."""
    query = """
        SELECT 
            id, 
            manufacturer_name, 
            created_at,
            updated_at,
            deleted_at
        FROM manufacturer  
    """
    conditions = []
    params = []

    if search:
        pattern = f"%{search}%"
        conditions.append("(manufacturer_name ILIKE %s)")
        params.extend([pattern])

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    safe_column = ALLOWED_SORT_COLUMNS.get(sort_by, "created_at")
    safe_order = ALLOWED_SORT_ORDERS.get(order.lower(), "ASC")

    query += f" ORDER BY {safe_column} {safe_order}, id ASC"

    if limit > 0 and offset > 0:
        query += " LIMIT %s OFFSET %s;"
        params.extend([limit, offset])
    elif limit > 0:
        query += " LIMIT %s;"
        params.extend([limit])
    elif offset > 0:
        query += " OFFSET %s;"
        params.extend([offset])
    else:
        query += ";"

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def get_manufacturer_by_id(manufacturer_id: int) -> dict | None:
    """Fetch a manufacturer by its ID."""
    query = """
        SELECT 
            id, 
            manufacturer_name, 
            created_at,
            updated_at,
            deleted_at
        FROM manufacturer
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (manufacturer_id,))
            return cur.fetchone()


def post_manufacturer(manufacturer_name: str) -> dict | int | None:
    """Insert a new manufacturer, return 409 on conflict, or None if not created."""
    query = """
        INSERT INTO manufacturer (manufacturer_name)
        VALUES (%s)
        RETURNING id, manufacturer_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (manufacturer_name,))
                new_manufacturer = cur.fetchone()
            conn.commit()
            return new_manufacturer
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def patch_manufacturer(
    manufacturer_id: int, manufacturer_name: str
) -> dict | int | None:
    """Update a manufacturer name, return 409 on conflict, or None if not found."""
    query = """
        UPDATE manufacturer
        SET manufacturer_name = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, manufacturer_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (manufacturer_name, manufacturer_id))
                updated_manufacturer = cur.fetchone()
            conn.commit()
            return updated_manufacturer
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def delete_manufacturer(manufacturer_id: int) -> dict | None:
    """Delete a manufacturer by its ID."""
    query = """
        DELETE FROM manufacturer
        WHERE id = %s
        RETURNING id, manufacturer_name;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (manufacturer_id,))
            deleted_manufacturer = cur.fetchone()
        conn.commit()
        return deleted_manufacturer