from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel, Field
from backend.app.services import manufacturers_service

router = APIRouter(prefix="/manufacturers", tags=["Manufacturers"])


class ManufacturerCreate(BaseModel):
    manufacturer_name: str = Field(
        ..., min_length=1, description="The name of the manufacturer to create"
    )


class ManufacturerUpdate(BaseModel):
    manufacturer_name: str = Field(
        ..., min_length=1, description="The new name for the manufacturer"
    )


@router.get("/")
def read_all_manufacturers(
    search: str | None = Query(default=None, description="Search by manufacturer name"),
    sort_by: Literal["created_at", "manufacturer_name"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory manufacturers with optional filtering, sorting, and pagination."""
    return manufacturers_service.get_all_manufacturers(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{manufacturer_id}")
def read_manufacturer_by_id(manufacturer_id: int):
    """Fetch a specific holiday inventory manufacturer by its ID."""
    manufacturer = manufacturers_service.get_manufacturer_by_id(
        manufacturer_id=manufacturer_id
    )
    if not manufacturer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturer with ID {manufacturer_id} not found",
        )
    return manufacturer


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_manufacturer(payload: ManufacturerCreate):
    """Create a new holiday inventory manufacturer."""
    created = manufacturers_service.post_manufacturer(
        manufacturer_name=payload.manufacturer_name.strip()
    )

    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Manufacturer '{payload.manufacturer_name}' already exists",
        )

    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturer '{payload.manufacturer_name}' not found",
        )

    return created


@router.patch("/{manufacturer_id}")
def update_manufacturer(manufacturer_id: int, payload: ManufacturerUpdate):
    """Update an existing holiday inventory manufacturer's name."""
    updated = manufacturers_service.patch_manufacturer(
        manufacturer_id=manufacturer_id,
        manufacturer_name=payload.manufacturer_name.strip(),
    )

    if updated == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Manufacturer '{payload.manufacturer_name}' already exists",
        )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturer with ID {manufacturer_id} not found",
        )

    return updated


@router.delete("/{manufacturer_id}")
def delete_manufacturer(manufacturer_id: int):
    """Delete a specific holiday inventory manufacturer by its ID."""
    deleted = manufacturers_service.delete_manufacturer(
        manufacturer_id=manufacturer_id
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturer with ID {manufacturer_id} not found",
        )
    return deleted