import psycopg
from backend.app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "collection_name": "collection_name",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


def get_all_collections(
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory collections with optional searching, sorting, and pagination."""
    query = """
        SELECT 
            id, 
            collection_name,
            created_at,
            updated_at,
            deleted_at
        FROM collection  
    """
    conditions = []
    params = []

    if search:
        pattern = f"%{search}%"
        conditions.append("(collection_name ILIKE %s)")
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


def get_collection_by_id(collection_id: int) -> dict | None:
    """Fetch a collection by its ID."""
    query = """
        SELECT 
            id, 
            collection_name,
            created_at,
            updated_at,
            deleted_at
        FROM collection
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (collection_id,))
            return cur.fetchone()


def post_collection(collection_name: str) -> dict | int | None:
    """Insert a new collection, return 409 on conflict, or None if not created."""
    query = """
        INSERT INTO collection (collection_name)
        VALUES (%s)
        RETURNING id, collection_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (collection_name,))
                new_collection = cur.fetchone()
            conn.commit()
            return new_collection
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def patch_collection(collection_id: int, collection_name: str) -> dict | int | None:
    """Update a collection name, return 409 on conflict, or None if not found."""
    query = """
        UPDATE collection
        SET collection_name = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, collection_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (collection_name, collection_id))
                updated_collection = cur.fetchone()
            conn.commit()
            return updated_collection
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def delete_collection(collection_id: int) -> dict | None:
    """Delete a collection by its ID."""
    query = """
        DELETE FROM collection
        WHERE id = %s
        RETURNING id, collection_name;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (collection_id,))
            deleted_collection = cur.fetchone()
        conn.commit()
        return deleted_collection