from __future__ import annotations

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.properties import ForeignKey

from recipes.database import Base


class Names(Base):
    __tablename__: str = "names"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)

    ingredients: Mapped[list[Ingredients]] = relationship(back_populates="recipe")
    steps: Mapped[list[Steps]] = relationship(back_populates="recipe")

    def to_dict(self) -> dict[str, int | str]:
        return {"id": self.id, "name": self.name}


class Ingredients(Base):
    __tablename__: str = "ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey("names.id"), index=True)

    ingredient: Mapped[str] = mapped_column(String, nullable=True)
    amount: Mapped[float] = mapped_column(Float, nullable=True)

    recipe: Mapped["Names"] = relationship(back_populates="ingredients")

    def to_dict(self) -> dict[str, int | str | float]:
        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "ingredient": self.ingredient,
            "amount": self.amount,
        }


class Steps(Base):
    __tablename__: str = "steps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey("names.id"), index=True)

    steps: Mapped[str] = mapped_column(String)

    recipe: Mapped[Names] = relationship(back_populates="steps")

    def to_dict(self) -> dict[str, int | str]:
        return {"id": self.id, "recipe_id": self.recipe_id, "steps": self.steps}
