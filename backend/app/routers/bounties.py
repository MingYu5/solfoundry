from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, Integer
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models.bounty import Bounty, BountyTier, BountyCategory, BountyStatus
from app.schemas.bounty import (
    BountyResponse, BountyListResponse, BountyCreate, BountyUpdate,
    AutocompleteResponse
)

router = APIRouter()

@router.get("/search", response_model=BountyListResponse)
def search_bounties(
    q: Optional[str] = Query(None, description="Full-text search keyword"),
    tier: Optional[str] = Query(None, description="Filter by tier (tier-1, tier-2, tier-3)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    status: Optional[str] = Query("open", description="Filter by status"),
    reward_min: Optional[int] = Query(None, description="Minimum reward"),
    reward_max: Optional[int] = Query(None, description="Maximum reward"),
    skills: Optional[str] = Query(None, description="Filter by skills (comma-separated)"),
    sort: Optional[str] = Query("newest", description="Sort by: newest, reward_high, reward_low, deadline"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search and filter bounties with full-text search support."""
    
    query = db.query(Bounty)
    
    # Full-text search across title and description
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Bounty.title.ilike(search_term),
                Bounty.description.ilike(search_term)
            )
        )
    
    # Filter by tier
    if tier:
        try:
            tier_enum = BountyTier[tier.upper().replace("-", "_")]
            query = query.filter(Bounty.tier == tier_enum)
        except KeyError:
            pass
    
    # Filter by category
    if category:
        try:
            cat_enum = BountyCategory[category.upper()]
            query = query.filter(Bounty.category == cat_enum)
        except KeyError:
            pass
    
    # Filter by status
    if status:
        try:
            status_enum = BountyStatus[status.upper()]
            query = query.filter(Bounty.status == status_enum)
        except KeyError:
            pass
    
    # Filter by skills
    if skills:
        skill_list = [s.strip().lower() for s in skills.split(",")]
        for skill in skill_list:
            query = query.filter(Bounty.skills.ilike(f"%{skill}%"))
    
    # Filter by reward range
    if reward_min is not None:
        # Extract numeric reward value
        query = query.filter(func.cast(func.substring(Bounty.reward, '[0-9]+'), Integer) >= reward_min)
    
    if reward_max is not None:
        query = query.filter(func.cast(func.substring(Bounty.reward, '[0-9]+'), Integer) <= reward_max)
    
    # Sorting
    if sort == "reward_high":
        query = query.order_by(func.cast(func.substring(Bounty.reward, '[0-9]+'), Integer).desc())
    elif sort == "reward_low":
        query = query.order_by(func.cast(func.substring(Bounty.reward, '[0-9]+'), Integer).asc())
    elif sort == "deadline":
        query = query.order_by(Bounty.deadline.asc())
    else:  # newest
        query = query.order_by(Bounty.created_at.desc())
    
    # Get total count
    total = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    bounties = query.offset(offset).limit(page_size).all()
    
    return {
        "bounties": bounties,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/autocomplete", response_model=AutocompleteResponse)
def autocomplete(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Get autocomplete suggestions for bounty search."""
    
    # Get unique titles that match the query
    results = db.query(Bounty.title).filter(
        Bounty.title.ilike(f"%{q}%")
    ).distinct().limit(limit).all()
    
    suggestions = [r[0] for r in results]
    
    return {"suggestions": suggestions}

@router.get("/", response_model=List[BountyResponse])
def list_bounties(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all bounties."""
    return db.query(Bounty).offset(skip).limit(limit).all()

@router.get("/{bounty_id}", response_model=BountyResponse)
def get_bounty(bounty_id: int, db: Session = Depends(get_db)):
    """Get a specific bounty by ID."""
    bounty = db.query(Bounty).filter(Bounty.id == bounty_id).first()
    if not bounty:
        raise HTTPException(status_code=404, detail="Bounty not found")
    return bounty

@router.post("/", response_model=BountyResponse)
def create_bounty(bounty: BountyCreate, db: Session = Depends(get_db)):
    """Create a new bounty."""
    db_bounty = Bounty(**bounty.dict())
    db.add(db_bounty)
    db.commit()
    db.refresh(db_bounty)
    return db_bounty

@router.patch("/{bounty_id}", response_model=BountyResponse)
def update_bounty(bounty_id: int, bounty: BountyUpdate, db: Session = Depends(get_db)):
    """Update a bounty."""
    db_bounty = db.query(Bounty).filter(Bounty.id == bounty_id).first()
    if not db_bounty:
        raise HTTPException(status_code=404, detail="Bounty not found")
    
    for key, value in bounty.dict(exclude_unset=True).items():
        setattr(db_bounty, key, value)
    
    db.commit()
    db.refresh(db_bounty)
    return db_bounty
