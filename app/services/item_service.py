import psycopg
from app.database import get_db_connection

ALLOWED_SORT_COLUMNS = {
    "created_at": "i.created_at",
    "item_name": "i.item_name",
    "sku": "i.sku",
    "actual_total_no": "i.actual_total_no",
}
ALLOWED_SORT_ORDERS = {"asc": "ASC", "desc": "DESC"}

ALLOWED_COLUMNS = {
    "manufacturer_id",
    "category_id",
    "collection_id",
    "bin_id",
    "item_name",
    "sku",
    "full_set",
    "org_total_no",
    "actual_total_no",
    "total_missing_no",
    "notes",
}


def get_all_items(
    search: str | None = None,
    sort_by: str = "created_at",
    order: str = "asc",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    """Fetch all holiday inventory items with optional filtering, sorting, and pagination.
    Args:
        search: Partial keyword to match across item name, SKU, category,
            collection, manufacturer, or bin number. Defaults to None.
        sort_by: Column name to sort results by (e.g., "created_at", "item_name"). Defaults to "created_at".
        order: Sort direction, either "asc" or "desc". Defaults to "asc".
        limit: Maximum number of items to return per page. Defaults to 0
        offset: Number of items to skip before returning results. Defaults to 0
    """

    query = """
        SELECT 
            i.id as item_id,
            m.id as manufacturer_id,
            m.manufacturer_name, 
            c.id as category_id,
            c.category_name, 
            c2.id as collection_id,
            c2.collection_name, 
            b.id as bin_id,
            b.bin_no, 
            i.created_at, 
            i.sku, 
            i.item_name, 
            i.full_set, 
            i.org_total_no, 
            i.actual_total_no, 
            i.total_missing_no, 
            i.notes 
        FROM item i 
        LEFT JOIN bin b ON i.bin_id = b.id 
        LEFT JOIN category c ON i.category_id = c.id
        LEFT JOIN collection c2 ON i.collection_id = c2.id
        LEFT JOIN manufacturer m ON i.manufacturer_id = m.id
    """
    conditions = []
    params = []

    if search:
        pattern = f"%{search}%"

        # Strict Hierarchical (Waterfall) Logic:
        # 1. Checks if collection name matches.
        # 2. If NO items match the collection name, it falls back to checking 
        #    categories, item names, manufacturers, and bins (blocking lower noise 
        #    if a higher tier match is active).
        conditions.append("""(
            c2.collection_name ILIKE %s
            OR (
                NOT EXISTS (
                    SELECT 1 
                    FROM item sub_i 
                    LEFT JOIN collection sub_c2 ON sub_i.collection_id = sub_c2.id 
                    WHERE sub_c2.collection_name ILIKE %s
                ) 
                AND (
                    c.category_name ILIKE %s 
                    OR i.item_name ILIKE %s 
                    OR m.manufacturer_name ILIKE %s 
                    OR b.bin_no::text ILIKE %s
                    OR i.sku ILIKE %s
                )
            )
        )""")
        params.extend([pattern, pattern, pattern, pattern, pattern, pattern, pattern])

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    safe_column = ALLOWED_SORT_COLUMNS.get(sort_by, "i.created_at")
    safe_order = ALLOWED_SORT_ORDERS.get(order.lower(), "ASC")

    # Single ORDER BY statement
    query += f" ORDER BY {safe_column} {safe_order}, i.id ASC"

    # Clean conditional handling for limit/offset
    if limit > 0 and offset > 0:
        query += f" LIMIT %s OFFSET %s;"
        params.extend([limit, offset])
    elif limit > 0:
        query += f" LIMIT %s;"
        params.extend([limit])
    elif offset > 0:
        query += f" OFFSET %s;"
        params.extend([offset])
    else:
        query += ";"

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


def get_item_by_id(item_id: int) -> dict | None:
    """Fetch an item by its ID.
    Args:
        item_id: The item ID to fetch.
    """
    query = """
        SELECT 
            id AS item_id,
            manufacturer_id,
            category_id,
            collection_id,
            bin_id,
            item_name,
            sku,
            full_set,
            org_total_no,
            actual_total_no,
            total_missing_no,
            notes,
            created_at,
            updated_at,
            deleted_at
        FROM item
        WHERE id = %s;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (item_id,))
            return cur.fetchone()


def post_item(item_data: dict) -> dict | None:
    """Create a new item and return the created record."""
    query = """
        INSERT INTO item (
            manufacturer_id,
            category_id,
            collection_id,
            bin_id,
            item_name,
            sku,
            full_set,
            org_total_no,
            actual_total_no,
            total_missing_no,
            notes
        )
        VALUES (
            %(manufacturer_id)s,
            %(category_id)s,
            %(collection_id)s,
            %(bin_id)s,
            %(item_name)s,
            %(sku)s,
            %(full_set)s,
            %(org_total_no)s,
            %(actual_total_no)s,
            %(total_missing_no)s,
            %(notes)s
        )
        RETURNING
            id AS item_id,
            manufacturer_id,
            category_id,
            collection_id,
            bin_id,
            item_name,
            sku,
            full_set,
            org_total_no,
            actual_total_no,
            total_missing_no,
            notes,
            created_at;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, item_data)
            new_item = cur.fetchone()
        conn.commit()
        return new_item


def patch_item(item_id: int, item_data: dict) -> dict | int | None:
    """Update an existing item."""
    filtered_data = {
        key: value for key, value in item_data.items() if key in ALLOWED_COLUMNS
    }
    if not filtered_data:
        return None

    set_clause = ", ".join(f"{key} = %({key})s" for key in filtered_data.keys())
    params = {**filtered_data, "id": item_id}

    query = f"""
        UPDATE item
        SET {set_clause}, updated_at = NOW()
        WHERE id = %(id)s
        RETURNING id AS item_id, id, manufacturer_id, category_id, collection_id, bin_id, item_name, sku, full_set, org_total_no, actual_total_no, total_missing_no, notes;
    """
    with get_db_connection() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(query, params)
                updated_item = cur.fetchone()
            conn.commit()
            return updated_item
        except psycopg.errors.UniqueViolation:
            conn.rollback()
            return 409
        except psycopg.errors.ForeignKeyViolation:
            conn.rollback()
            return 404


def delete_item(item_id: int) -> bool:
    """Delete an item by its ID.
    Args:
        item_id: The ID of the item to delete.
    """
    query = "DELETE FROM item WHERE id = %s RETURNING id;"
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (item_id,))
            deleted_item = cur.fetchone()
        conn.commit()
        return bool(deleted_item)