from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.properties import ForeignKey

from recipes.database import Base


class Names(Base):
    __tablename__ = "names"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)


    def to_dict(self):
        return {"id": self.id, "name": self.name}


class Ingredients(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey("names.id"), index=True)

    ingredient: Mapped[str] = mapped_column(String, nullable=True)
    amount: Mapped[float] = mapped_column(Float, nullable=True)

    recipe = relationship("Names", backref="ingredients")

    def to_dict(self):
        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "ingredient": self.ingredient,
            "amount": self.amount,
        }


class Steps(Base):
    __tablename__ = "steps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey("names.id"), index=True)

    steps: Mapped[str] = mapped_column(String)

    recipe = relationship("Names", backref="steps")

    def to_dict(self):
        return {"id": self.id, "recipe_id": self.recipe_id, "steps": self.steps}
