from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel, Field
from backend.app.services import categories_service

router = APIRouter(prefix="/categories", tags=["Categories"])


class CategoryCreate(BaseModel):
    category_name: str = Field(..., min_length=1, description="The name of the category to create")


class CategoryUpdate(BaseModel):
    category_name: str = Field(..., min_length=1, description="The new name for the category")


@router.get("/")
def read_all_categories(
    search: str | None = Query(default=None, description="Search by category name"),
    sort_by: Literal["created_at", "category_name"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory categories with optional filtering, sorting, and pagination."""
    return categories_service.get_all_categories(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{category_id}")
def read_category_by_id(category_id: int):
    """Fetch a specific holiday inventory category by its ID."""
    category = categories_service.get_by_cat_id(category_id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )
    return category


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate):
    """Create a new holiday inventory category."""
    created = categories_service.post_category(category_name=payload.category_name.strip())

    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Category '{payload.category_name}' already exists",
        )

    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category '{payload.category_name}' not found",
        )

    return created


@router.patch("/{category_id}")
def update_category(category_id: int, payload: CategoryUpdate):
    """Update an existing holiday inventory category's name."""
    updated = categories_service.patch_category(
        category_id=category_id, category_name=payload.category_name.strip()
    )

    if updated == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Category '{payload.category_name}' already exists",
        )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )

    return updated


@router.delete("/{category_id}")
def delete_category(category_id: int):
    """Delete a specific holiday inventory category by its ID."""
    deleted = categories_service.delete_category(category_id=category_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with ID {category_id} not found",
        )
    return deleted