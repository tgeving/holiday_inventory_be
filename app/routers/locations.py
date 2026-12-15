from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel, Field
from backend.app.services import locations_service

router = APIRouter(prefix="/locations", tags=["Locations"])


class LocationCreate(BaseModel):
    location_name: str = Field(..., min_length=1, description="The name of the location to create")


class LocationUpdate(BaseModel):
    location_name: str = Field(..., min_length=1, description="The new name for the location")


@router.get("/")
def read_all_locations(
    search: str | None = Query(default=None, description="Search by location name"),
    sort_by: Literal["created_at", "location_name"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory locations with optional filtering, sorting, and pagination."""
    return locations_service.get_all_locations(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{location_id}")
def read_location_by_id(location_id: int):
    """Fetch a specific holiday inventory location by its ID."""
    location = locations_service.get_location_by_id(location_id=location_id)
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )
    return location


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_location(payload: LocationCreate):
    """Create a new holiday inventory location."""
    created = locations_service.post_location(location_name=payload.location_name.strip())

    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Location '{payload.location_name}' already exists",
        )

    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location '{payload.location_name}' not found",
        )

    return created


@router.patch("/{location_id}")
def update_location(location_id: int, payload: LocationUpdate):
    """Update an existing holiday inventory location's name."""
    updated = locations_service.patch_location(
        location_id=location_id, location_name=payload.location_name.strip()
    )

    if updated == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Location '{payload.location_name}' already exists",
        )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )

    return updated


@router.delete("/{location_id}")
def delete_location(location_id: int):
    """Delete a specific holiday inventory location by its ID."""
    deleted = locations_service.delete_location(location_id=location_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Location with ID {location_id} not found",
        )
    return deleted
