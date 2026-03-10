from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey 
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional

db = SQLAlchemy()


class User(db.Model):
    __tablename__="users_"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    username: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    profile: Mapped[Optional["UserProfile"]] = relationship( back_populates="user")
    favorites: Mapped[List["Favorite"]] = relationship(back_populates="user")


    def serialize(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            # do not serialize the password, its a security breach
        }


class UserProfile(db.Model):
    __tablename__="user_profiles_"
    id: Mapped[int] = mapped_column(primary_key=True)
    bio: Mapped[Optional[str]] = mapped_column(String(500))
    personal_url: Mapped[Optional[str]] = mapped_column(String(500))
    user_id: Mapped[int] = mapped_column(ForeignKey("users_.id"), unique=True)

    user: Mapped["User"] = relationship(back_populates="profile")
    def serialize(self):
        return {
            "id": self.id,
            "bio": self.bio,
            "personal_url": self.personal_url,
            "user_id": self.user_id
            
        }

class Planet(db.Model):
    __tablename__="planets_"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String(120))
    description: Mapped[Optional[str]] = mapped_column(String(500))

    characters: Mapped[List["Character"]] = relationship(back_populates="homeworld")
    
    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }

class Character(db.Model):
    __tablename__="characters_"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String(120))
    bio: Mapped[Optional[str]] = mapped_column(String(500))
    
    planet_id: Mapped[int] = mapped_column(ForeignKey("planets_.id"))
   
    homeworld: Mapped["Planet"] = relationship(back_populates="characters")
    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "bio": self.bio,
            "planet_id": self.planet_id
        }

class Favorite(db.Model):
    __tablename__="favorite_"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users_.id"))
    planet_id: Mapped[Optional[int]] = mapped_column(ForeignKey("planets_.id"))
    character_id: Mapped[Optional[int]] = mapped_column(ForeignKey("characters_.id"))

    user: Mapped["User"] = relationship(back_populates="favorites")

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "planet_id": self.planet_id,
            "character_id": self.character_id
        }
   
