from sqlalchemy import Column, String, Boolean, DateTime, Integer, ForeignKey, select
from sqlalchemy.orm import relationship
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import event
import json
from datetime import datetime

from .base import BaseModel


class AnonymousUser(BaseModel):
    __tablename__ = "anonymous_users"
    session_id = Column(String, nullable=False, unique=True)
    locale = Column(String, default="en-SG")
    last_active = Column(DateTime, nullable=False)
    device_info = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    timezone = Column(String, default="UTC")
    dark_mode = Column(Boolean, default=False)
    searches = relationship("AnonymousUserSearch", back_populates="anonymous_user")


class User(BaseModel):
    __tablename__ = "users"
    email = Column(String, unique=True, nullable=False)
    searches = relationship("Search", back_populates="user")
    settings = relationship("UserSettings", back_populates="user", uselist=False)
    clicks = relationship("UserClick", back_populates="user")
    notifications = relationship("UserNotification", back_populates="user")
    saved_items = relationship("UserSavedItem", back_populates="user")
    personalisation = relationship("UserPersonalisation", back_populates="user")
    recommendations = relationship("Recommendation", back_populates="user")
    slug = Column(String, nullable=False)

    @classmethod
    async def migrate_from_anonymous(cls, db: AsyncSession, anonymous_user: AnonymousUser, email: str, slug: str) -> 'User':
        user = cls(email=email, slug=slug)
        db.add(user)
        await db.flush()

        settings = UserSettings(
            user_id=user.id,
            locale=anonymous_user.locale,
            dark_mode=anonymous_user.dark_mode,
            timezone=anonymous_user.timezone,
            save_search_history=True,
            personalized_recommendations=True,
            email_notifications=True,
            push_notifications=True,
            marketing_emails=False,
            date_format="YYYY-MM-DD",
            profile_visibility="private",
            data_collection=True,
            analytics_tracking=True,
        )
        db.add(settings)

        if anonymous_user.search_history and anonymous_user.search_history != "[]":
            try:
                search_history = json.loads(anonymous_user.search_history)
                for search_data in search_history:
                    search = Search(
                        user_id=user.id,
                        query=search_data.get("query", ""),
                        filters=search_data.get("filters", "{}"),
                        created_at=datetime.fromisoformat(search_data.get("created_at", datetime.utcnow().isoformat())),
                    )
                    db.add(search)
            except json.JSONDecodeError:
                pass

        personalisation = UserPersonalisation(
            user_id=user.id,
            version=1,
            personalisation_data="",
            user_modified=False,
        )
        db.add(personalisation)

        await db.commit()
        return user


@event.listens_for(User, 'after_insert')
def create_user_settings(mapper, connection, target):
    from sqlalchemy import insert
    settings = UserSettings(
        user_id=target.id,
        locale="en-SG",
        save_search_history=True,
        personalized_recommendations=True,
        dark_mode=False,
        email_notifications=True,
        push_notifications=True,
        marketing_emails=False,
        timezone="UTC",
        date_format="YYYY-MM-DD",
        profile_visibility="private",
        data_collection=True,
        analytics_tracking=True,
    )
    connection.execute(
        insert(UserSettings).values(
            user_id=target.id,
            locale=settings.locale,
            save_search_history=settings.save_search_history,
            personalized_recommendations=settings.personalized_recommendations,
            dark_mode=settings.dark_mode,
            email_notifications=settings.email_notifications,
            push_notifications=settings.push_notifications,
            marketing_emails=settings.marketing_emails,
            timezone=settings.timezone,
            date_format=settings.date_format,
            profile_visibility=settings.profile_visibility,
            data_collection=settings.data_collection,
            analytics_tracking=settings.analytics_tracking,
        )
    )


@event.listens_for(User, 'after_insert')
def create_user_personalisation(mapper, connection, target):
    from sqlalchemy import insert
    personalisation = UserPersonalisation(
        user_id=target.id,
        version=1,
        personalisation_data="",
        user_modified=False,
    )
    connection.execute(
        insert(UserPersonalisation).values(
            user_id=target.id,
            version=personalisation.version,
            personalisation_data=personalisation.personalisation_data,
            user_modified=personalisation.user_modified,
        )
    )


class UserSettings(BaseModel):
    __tablename__ = "user_settings"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="settings")
    locale = Column(String, nullable=False)
    save_search_history = Column(Boolean, default=True)
    personalized_recommendations = Column(Boolean, default=True)
    dark_mode = Column(Boolean, default=False)
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=True)
    marketing_emails = Column(Boolean, default=False)
    timezone = Column(String, default="UTC")
    date_format = Column(String, default="YYYY-MM-DD")
    profile_visibility = Column(String, default="private")
    data_collection = Column(Boolean, default=True)
    analytics_tracking = Column(Boolean, default=True)


class UserClick(BaseModel):
    __tablename__ = "user_clicks"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="clicks")
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="clicks")
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="clicks")


class UserNotification(BaseModel):
    __tablename__ = "user_notifications"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user = relationship("User", back_populates="notifications")
    session_id = Column(String, nullable=False)
    notification_type = Column(String, nullable=False)
    notification_data = Column(String, nullable=False)
    read = Column(Boolean, default=False)
    url = Column(String, nullable=False)


class UserSavedItem(BaseModel):
    __tablename__ = "user_saved_items"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="saved_items")
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product = relationship("Product", back_populates="saved_items")
    search_id = Column(Integer, ForeignKey("searches.id"), nullable=False)
    search = relationship("Search", back_populates="saved_items")


class UserPersonalisation(BaseModel):
    __tablename__ = "user_personalisation"
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="personalisation")
    version = Column(Integer, nullable=False)
    personalisation_data = Column(String, nullable=False)
    user_modified = Column(Boolean, default=False)
