from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from app.services import item_service
from pydantic import BaseModel, Field

router = APIRouter(prefix="/items", tags=["Items"])


class ItemCreate(BaseModel):
    manufacturer_id: int | None = Field(default=None, description="The manufacturer ID for the item")
    collection_id: int | None = Field(default=None, description="The collection ID for the item")
    category_id: int | None = Field(default=None, description="The category ID for the item")
    bin_id: int | None = Field(default=None, description="The bin ID for the item")
    sku: str = Field(..., description="The SKU of the item to create")
    item_name: str = Field(..., description="The name of the item to create")
    full_set: str | None = Field(default=None, description="The full set of the item to create")
    org_total_no: int | None = Field(default=None, description="The original total number of the item to create")
    actual_total_no: int | None = Field(default=None, description="The actual total number of the item to create")
    total_missing_no: int | None = Field(default=None, description="The total number of missing items")
    price: int | None = Field(default=None, description="The price of the item to create")
    notes: str | None = Field(default=None, description="Notes about the item")


class ItemUpdate(BaseModel):
    item_id: int | None = Field(default=None, description="The ID for the item")
    manufacturer_id: int | None = Field(default=None, description="The manufacturer ID for the item")
    collection_id: int | None = Field(default=None, description="The collection ID for the item")
    category_id: int | None = Field(default=None, description="The category ID for the item")
    bin_id: int | None = Field(default=None, description="The bin ID for the item")
    sku: str | None = Field(default=None, description="The SKU of the item to update")
    item_name: str | None = Field(default=None, description="The name of the item to update")
    full_set: str | None = Field(default=None, description="The full set of the item to update")
    org_total_no: int | None = Field(default=None, description="The original total number of the item to update")
    actual_total_no: int | None = Field(default=None, description="The actual total number of the item to update")
    total_missing_no: int | None = Field(default=None, description="The total number of missing items")
    price: int | None = Field(default=None, description="The price of the item to update")
    notes: str | None = Field(default=None, description="Notes about the item")


@router.get("/")
def read_all_items(
    search: str | None = Query(default=None, description="Search by item name or SKU"),
    sort_by: Literal["created_at", "item_name", "sku", "actual_total_no"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory items with optional filtering, sorting, and pagination.
    Args:
        search: Partial keyword to match across item name, SKU, category,
            collection, manufacturer, or bin number.
        sort_by: Column name to sort results by (e.g., "created_at", "item_name").
        order: Sort direction, either "asc" or "desc".
        limit: Maximum number of items to return per page.
        offset: Number of items to skip before returning results.
    """
    return item_service.get_all_items(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{item_id}")
def read_item_by_id(item_id: int):
    """Fetch a specific holiday inventory item by its ID.
    Args:
        item_id: The ID of the item to fetch.
    """
    item_record = item_service.get_item_by_id(item_id=item_id)
    if not item_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found",
        )
    return item_record


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate):
    """Create a new holiday inventory item."""
    created = item_service.post_item(item_data=payload.model_dump())

    if created == 422:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid data provided for item creation",
        )
    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Item with SKU '{payload.sku}' already exists",
        )
    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bin with ID {payload.bin_id} not found",
        )

    return created


@router.patch("/{item_id}")
def update_item(item_id: int, payload: ItemUpdate):
    """Update an existing holiday inventory item.
    Args:
        item_id: The ID of the item to update.
        payload: JSON body containing the updated item information.
    """
    updated = item_service.patch_item(
        item_id=item_id, item_data=payload.model_dump(exclude_unset=True)
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found",
        )
    return updated


@router.delete("/{item_id}")
def delete_item(item_id: int):
    """Delete a specific holiday inventory item by its ID.
    Args:
        item_id: The ID of the item to delete.
    """
    deleted = item_service.delete_item(item_id=item_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found",
        )
    return deleted