import psycopg
from backend.app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "location_name": "location_name",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


def get_all_locations(
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory locations with optional searching, sorting, and pagination."""
    query = """
        SELECT 
            id, 
            location_name, 
            created_at,
            updated_at,
            deleted_at
        FROM location  
    """
    conditions = []
    params = []

    if search is not None:
        conditions.append("location_name ILIKE %s")
        params.append(f"%{search}%")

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


def get_location_by_id(location_id: int) -> dict | None:
    """Fetch a location by its ID."""
    query = """
        SELECT 
            id, 
            location_name, 
            created_at,
            updated_at,
            deleted_at
        FROM location
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (location_id,))
            return cur.fetchone()


def post_location(location_name: str) -> dict | int | None:
    """Insert a new location, return 409 on conflict, or None if not created."""
    query = """
        INSERT INTO location (location_name)
        VALUES (%s)
        RETURNING id, location_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (location_name,))
                new_location = cur.fetchone()
            conn.commit()
            return new_location
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def patch_location(location_id: int, location_name: str) -> dict | int | None:
    """Update a location name, return 409 on conflict, or None if not found."""
    query = """
        UPDATE location
        SET location_name = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, location_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (location_name, location_id))
                updated_location = cur.fetchone()
            conn.commit()
            return updated_location
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def delete_location(location_id: int) -> dict | None:
    """Delete a location by its ID."""
    query = """
        DELETE FROM location
        WHERE id = %s
        RETURNING id, location_name;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (location_id,))
            deleted_location = cur.fetchone()
        conn.commit()
        return deleted_location
    