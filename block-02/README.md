# block-02 – Szolgáltatóválasztó (router)

A `router.py` modul a `route(task, providers)` függvényt biztosítja, amely
a megadott feladathoz a legjobb szolgáltató nevét adja vissza (vagy `None`-t).

## Szabályok

- Nincs hálózati hívás, nincs automatikus fizetős fallback.
- A bemenet nem módosul.

## Használat

```python
from router import route

task = {"private": True, "vision": False, "max_cost": 5, "min_quality": 3}
providers = [
    {"name": "local-a", "local": True, "vision": False, "enabled": True,
     "cost": 2, "quality": 4, "free_left": 0},
]
print(route(task, providers))  # "local-a"
```
