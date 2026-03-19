from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class BountyTierEnum(str, Enum):
    tier_1 = "tier-1"
    tier_2 = "tier-2"
    tier_3 = "tier-3"

class BountyCategoryEnum(str, Enum):
    frontend = "frontend"
    backend = "backend"
    fullstack = "fullstack"
    devops = "devops"

class BountyStatusEnum(str, Enum):
    open = "open"
    claimed = "claimed"
    completed = "completed"
    cancelled = "cancelled"

class BountyBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: str
    tier: BountyTierEnum = BountyTierEnum.tier_1
    category: BountyCategoryEnum = BountyCategoryEnum.backend
    reward: str
    deadline: datetime
    skills: Optional[str] = None

class BountyCreate(BountyBase):
    pass

class BountyUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tier: Optional[BountyTierEnum] = None
    category: Optional[BountyCategoryEnum] = None
    status: Optional[BountyStatusEnum] = None
    skills: Optional[str] = None

class SubmissionSchema(BaseModel):
    id: int
    user_id: str
    pr_url: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class BountyResponse(BountyBase):
    id: int
    status: BountyStatusEnum
    created_at: datetime
    updated_at: datetime
    submissions: List[SubmissionSchema] = []
    
    class Config:
        from_attributes = True

class BountyListResponse(BaseModel):
    bounties: List[BountyResponse]
    total: int
    page: int
    page_size: int

class AutocompleteResponse(BaseModel):
    suggestions: List[str]
