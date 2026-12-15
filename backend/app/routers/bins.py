import psycopg
from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel, Field
from backend.app.services import bins_service

router = APIRouter(prefix="/bins", tags=["Bins"])


class BinCreate(BaseModel):
    bin_no: int = Field(..., description="The bin number to create")


class BinUpdate(BaseModel):
    bin_no: int = Field(..., description="The new bin number")


@router.get("/")
def read_all_bins(
    search: int | None = Query(default=None, description="Search by exact bin number"),
    sort_by: Literal["created_at", "bin_no"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory bins with optional filtering, sorting, and pagination.
    Args:
        search: Exact bin number to match.
        sort_by: Column name to sort results by (e.g., "created_at", "bin_no").
        order: Sort direction, either "asc" or "desc".
        limit: Maximum number of items to return per page.
        offset: Number of items to skip before returning results.
    """
    return bins_service.get_all_bins(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{bin_id}")
def read_bin_by_id(bin_id: int):
    """Fetch a specific holiday inventory bin by its ID.
    Args:
        bin_id: The ID of the bin to fetch.
    """
    bin_record = bins_service.get_bin_by_id(bin_id=bin_id)
    if not bin_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bin with ID {bin_id} not found",
        )
    return bin_record


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_bin(payload: BinCreate):
    """Create a new holiday inventory bin."""
    created = bins_service.post_bin(bin_no=payload.bin_no)
    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Bin number {payload.bin_no} already exists",
        )
    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bin with Name {payload.bin_no} not found",
        )
    
    return created


@router.patch("/{bin_id}")
def update_bin(bin_id: int, payload: BinUpdate):
    """Update an existing holiday inventory bin's number.
    Args:
        bin_id: The ID of the bin to update.
        payload: JSON body containing the new bin_no.
    """
    updated = bins_service.patch_bin(bin_id=bin_id, bin_no=payload.bin_no)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bin with ID {bin_id} not found",
        )
    return updated


@router.delete("/{bin_id}")
def delete_bin(bin_id: int):
    """Delete a specific holiday inventory bin by its ID.
    Args:
        bin_id: The ID of the bin to delete.
    """
    deleted = bins_service.delete_bin(bin_id=bin_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Bin with ID {bin_id} not found",
        )
    return deleted
