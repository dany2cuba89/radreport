"""Utility functions for RadReport."""

from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Study


async def generate_accession_number(db: AsyncSession) -> str:
    """Generate a unique accession number in format: ACC-YYYY-NNNNNN"""
    year = datetime.utcnow().year
    prefix = f"ACC-{year}-"

    # Find the highest number for this year
    result = await db.execute(
        select(func.max(Study.accession_number))
        .where(Study.accession_number.like(f"{prefix}%"))
    )
    max_acc = result.scalar()

    if max_acc:
        # Extract the number part and increment
        try:
            num = int(max_acc.split("-")[-1]) + 1
        except (ValueError, IndexError):
            num = 1
    else:
        num = 1

    return f"{prefix}{num:06d}"