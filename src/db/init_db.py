from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.crud.crud_user import user as crud_user
from src.schemas.user import UserCreate

async def init_db(db: AsyncSession) -> None:
    # Tables should be created with Alembic migrations
    # But if you don't want to use migrations, create tables here
    # from src.db.base_class import Base
    # from src.db.session import engine
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)

    user = await crud_user.get_by_email(db, email=settings.FIRST_SUPERUSER)
    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
            full_name="Initial Super User",
        )
        user = await crud_user.create(db, obj_in=user_in)
