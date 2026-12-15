import psycopg
from backend.app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "bin_no": "bin_no",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}


def get_all_bins(
    search: int | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory bins with optional searching, sorting, and pagination.
    Args:
        search: Exact bin number to match. Defaults to None.
        sort_by: Column name to sort results by (e.g., "created_at", "bin_no"). Defaults to "created_at".
        order: Sort direction, either "asc" or "desc". Defaults to "asc".
        limit: Maximum number of items to return per page. Defaults to 50.
        offset: Number of items to skip before returning results. Defaults to 0.
    """
    query = """
        SELECT 
            id, 
            bin_no, 
            created_at,
            updated_at,
            deleted_at
        FROM bin  
    """
    conditions = []
    params = []

    if search is not None:
        conditions.append("bin_no = %s")
        params.append(search)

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


def get_bin_by_id(bin_id: int) -> dict | None:
    """Fetch a bin by its ID.
    Args:
        bin_id: The bin ID to fetch.
    """
    query = """
        SELECT 
            id, 
            bin_no, 
            created_at,
            updated_at,
            deleted_at
        FROM bin
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (bin_id,))
            return cur.fetchone()

def post_bin(bin_no: int) -> dict | None:
    """Insert a new bin number, or return None on unique constraint violation."""
    query = """
        INSERT INTO bin (bin_no)
        VALUES (%s)
        RETURNING id, bin_no, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, (bin_no,))
                new_bin = cur.fetchone()
            conn.commit()
            return new_bin
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409

def patch_bin(bin_id: int, bin_no: int) -> dict | None:
    """Update a bin number and return the updated record.
    Args:
        bin_id: The ID of the bin to update.
        bin_no: The new bin number.
    """
    query = """
        UPDATE bin
        SET bin_no = %s, updated_at = NOW()
        WHERE id = %s
        RETURNING id, bin_no, created_at, updated_at, deleted_at;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (bin_no, bin_id))
            updated_bin = cur.fetchone()
        conn.commit()
        return updated_bin


def delete_bin(bin_id: int) -> dict | None:
    """Delete a bin by its ID and return the deleted record.
    Args:
        bin_id: The ID of the bin to delete.
    """
    query = """
        DELETE FROM bin
        WHERE id = %s
        RETURNING id, bin_no;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (bin_id,))
            deleted_bin = cur.fetchone()
        conn.commit()
        return deleted_bin
