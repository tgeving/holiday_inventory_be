from typing import Literal
from fastapi import APIRouter, Query, HTTPException, status
from pydantic import BaseModel, Field
from backend.app.services import collections_service

router = APIRouter(prefix="/collections", tags=["Collections"])


class CollectionCreate(BaseModel):
    collection_name: str = Field(..., min_length=1, description="The name of the collection to create")


class CollectionUpdate(BaseModel):
    collection_name: str = Field(..., min_length=1, description="The new name for the collection")


@router.get("/")
def read_all_collections(
    search: str | None = Query(default=None, description="Search by collection name"),
    sort_by: Literal["created_at", "collection_name"] = Query(
        default="created_at", description="Column to sort by"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc", description="Sort direction"
    ),
    limit: int = Query(default=0, ge=0, le=100, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Number of items to skip"),
):
    """Fetch all holiday inventory collections with optional filtering, sorting, and pagination."""
    return collections_service.get_all_collections(
        search=search,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset,
    )


@router.get("/{collection_id}")
def read_collection_by_id(collection_id: int):
    """Fetch a specific holiday inventory collection by its ID."""
    collection = collections_service.get_collection_by_id(collection_id=collection_id)
    if not collection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection with ID {collection_id} not found",
        )
    return collection


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_collection(payload: CollectionCreate):
    """Create a new holiday inventory collection."""
    created = collections_service.post_collection(collection_name=payload.collection_name.strip())

    if created == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Collection '{payload.collection_name}' already exists",
        )

    if not created:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection '{payload.collection_name}' not found",
        )

    return created


@router.patch("/{collection_id}")
def update_collection(collection_id: int, payload: CollectionUpdate):
    """Update an existing holiday inventory collection's name."""
    updated = collections_service.patch_collection(
        collection_id=collection_id, collection_name=payload.collection_name.strip()
    )

    if updated == 409:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Collection '{payload.collection_name}' already exists",
        )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection with ID {collection_id} not found",
        )

    return updated


@router.delete("/{collection_id}")
def delete_collection(collection_id: int):
    """Delete a specific holiday inventory collection by its ID."""
    deleted = collections_service.delete_collection(collection_id=collection_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection with ID {collection_id} not found",
        )
    return deleted
