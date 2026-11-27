# Recipes API — Next Steps

Roadmap of remaining work, based on the current `recipes/recipes.py` and
`recipes/model.py`.

---

## 1. Ingredient / step sub-resources — SCAFFOLDED, NOT IMPLEMENTED

The routes exist but are stubs. `Ingredients` / `Steps` have their own ids, so
these let callers change one child row instead of replacing the whole list.

| Method | Path | Current state |
|---|---|---|
| `POST`   | `/{recipe_id}/ingredients` | checks recipe exists, then does nothing (no create/commit/return) |
| `PATCH`  | `/{recipe_id}/ingredients/{ingredient_id}` | `pass` |
| `DELETE` | `/{recipe_id}/ingredients/{ingredient_id}` | `pass` |
| `POST`   | `/{recipe_id}/steps` | `pass` |
| `PATCH`  | `/{recipe_id}/steps/{step_id}` | `pass` |
| `DELETE` | `/{recipe_id}/steps/{step_id}` | `pass` |

What each still needs:
- **Add** — validate, create the row, `db.add` / `commit` / `refresh`, return `to_dict()`. Use `201`.
- **Change** — fetch the row, verify `row.recipe_id == recipe_id` (else 404), apply only provided fields, commit/refresh, return.
- **Delete** — fetch, verify ownership, `db.delete` / `commit`, return no body (`204`).
- Validate like the parent routes: non-empty `ingredient`/`step`, positive `amount`.
- Scalar params (`ingredient: str, amount: float`) currently become **query params**;
  prefer a Pydantic body (`class IngredientIn(BaseModel): ingredient: str; amount: float`).

Example (`add_ingredient`):
```python
@router.post("/{recipe_id}/ingredients", status_code=201)
def add_ingredient(
    recipe_id: int,
    payload: IngredientIn,
    db: Session = Depends(database.get_db),
):
    recipe = db.get(Names, recipe_id)
    if not recipe:
        return response("Not found", 404)
    if not payload.ingredient:
        return response("Ingredient name cannot be empty", 400)
    if payload.amount <= 0:
        return response("Ingredient amount must be positive", 400)

    row = Ingredients(
        recipe_id=recipe_id,
        ingredient=payload.ingredient,
        amount=payload.amount,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row.to_dict()
```

Tradeoff: replace-all (one request, `PATCH /{recipe_id}`) vs sub-resources
(more requests, but no orphan handling and safer concurrent edits). You can keep both.

---

## 2. Search & filtering on the list route — TODO

Extend `GET /` with query params rather than new paths:

- `?q=chicken` -> `Names.name.ilike(f"%{q}%")`
- `?ingredient=tomato` -> join `Ingredients` and filter
- `?sort=name` / `?order=asc`
- `?max_ingredients=5`

---

## 3. Count / metadata — TODO

`GET /count` -> `{"count": db.query(Names).count()}`

Pairs with the existing `limit`/`offset` for pagination UIs.

---

## 4. Convenience routes — TODO

- `GET /random` — `db.query(Names).order_by(func.random()).first()`
  (Postgres; use `func.rand()` on SQLite)
- `POST /{recipe_id}/duplicate` — clone a recipe (reuses child-creation code)
- `POST /bulk` — create many recipes in one transaction

---

## 5. Route-ordering trap

Static routes (`/count`, `/random`) MUST be declared **before** `/{recipe_id}`,
or FastAPI matches `count` as `recipe_id` and fails with a 422 (not an int).

```python
@router.get("/count")        # first
...
@router.get("/random")       # then
...
@router.get("/{recipe_id}")  # catch-all last
```

---

## 6. Cascade requirement (model.py) — STILL TODO

`model.py` still uses plain `backref="ingredients"` / `backref="steps"` with no
cascade. `update_recipe` replaces the ingredient list (`recipe.ingredients = [...]`),
which leaves the old rows behind with `recipe_id = NULL` instead of deleting them.
This is a real orphan leak until cascade is added:

```python
from sqlalchemy.orm import relationship, backref

# in Ingredients and Steps
recipe = relationship(
    "Names", backref=backref("ingredients", cascade="all, delete-orphan")
)
# and
recipe = relationship(
    "Names", backref=backref("steps", cascade="all, delete-orphan")
)
```

Alternative (DB-level, needs a migration):
`ForeignKey("names.id", ondelete="CASCADE")` + `passive_deletes=True`.

---

## Not worth adding yet

Auth, API versioning, ETags, export/PDF — real eventually, but they add
surface area before the core CRUD is clean.

---

## Suggested implementation order

1. Add delete-orphan cascade in `model.py` (section 6) — cheap and fixes the
   orphan leak already present in `update_recipe`.
2. Finish the section 1 stubs (ingredients first, then steps).
3. `GET /count` (mind section 5 ordering), then `GET /random`.
4. Search/filter params on `GET /`.
5. Optionally switch `if steps:` -> `if steps is not None:` to allow clearing steps.
