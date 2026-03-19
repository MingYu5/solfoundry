from sqlalchemy import Column, Integer, String, Text, DateTime, Index, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class BountyTier(str, enum.Enum):
    TIER_1 = "tier-1"
    TIER_2 = "tier-2"
    TIER_3 = "tier-3"

class BountyCategory(str, enum.Enum):
    FRONTEND = "frontend"
    BACKEND = "backend"
    FULLSTACK = "fullstack"
    DEVOPS = "devops"

class BountyStatus(str, enum.Enum):
    OPEN = "open"
    CLAIMED = "claimed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Bounty(Base):
    __tablename__ = "bounties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    tier = Column(Enum(BountyTier), default=BountyTier.TIER_1)
    category = Column(Enum(BountyCategory), default=BountyCategory.BACKEND)
    status = Column(Enum(BountyStatus), default=BountyStatus.OPEN)
    reward = Column(String(50), nullable=False)
    deadline = Column(DateTime, nullable=False)
    skills = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    submissions = relationship("Submission", back_populates="bounty")

    __table_args__ = (
        Index('idx_bounties_tier', 'tier'),
        Index('idx_bounties_category', 'category'),
        Index('idx_bounties_status', 'status'),
    )

class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    bounty_id = Column(Integer, ForeignKey("bounties.id"))
    user_id = Column(String(100), nullable=False)
    pr_url = Column(String(500))
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, server_default=func.now())
    
    bounty = relationship("Bounty", back_populates="submissions")
