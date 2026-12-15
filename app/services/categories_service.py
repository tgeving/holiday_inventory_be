import psycopg
from backend.app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "category_name": "category_name",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


def get_all_categories(
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory categories with optional searching, sorting, and pagination."""
    query = """
        SELECT 
            id, 
            category_name,
            created_at,
            updated_at,
            deleted_at
        FROM category  
    """
    conditions = []
    params = []

    if search:
        pattern = f"%{search}%"
        conditions.append("(category_name ILIKE %s)")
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


def get_by_cat_id(category_id: int) -> dict | None:
    """Fetch a category by its ID."""
    query = """
        SELECT 
            id, 
            category_name,
            created_at,
            updated_at,
            deleted_at
        FROM category
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (category_id,))
            return cur.fetchone()


def post_category(category_name: str) -> dict | int | None:
    """Insert a new category, return 409 on conflict, or None if not created."""
    query = """
        INSERT INTO category (category_name)
        VALUES (%s)
        RETURNING id, category_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (category_name,))
                new_category = cur.fetchone()
            conn.commit()
            return new_category
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def patch_category(category_id: int, category_name: str) -> dict | int | None:
    """Update a category name, return 409 on conflict, or None if not found."""
    query = """
        UPDATE category
        SET category_name = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, category_name, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (category_name, category_id))
                updated_category = cur.fetchone()
            conn.commit()
            return updated_category
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409


def delete_category(category_id: int) -> dict | None:
    """Delete a category by its ID."""
    query = """
        DELETE FROM category
        WHERE id = %s
        RETURNING id, category_name;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (category_id,))
            deleted_category = cur.fetchone()
        conn.commit()
        return deleted_category