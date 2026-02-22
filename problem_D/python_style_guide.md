# Python Style Guide — Vantage Engineering

**Version 2.4 · Last updated February 2026**

This guide supplements PEP 8. If something isn't covered here, fall back to PEP 8. If PEP 8 and this guide conflict, **this guide wins**.

---

## 1. Naming

### 1.1 Prefixes & Suffixes

- Private helpers that exist solely to support one public function must be named `_<public_fn>_<verb>`.
  ```python
  # Good
  def process_invoice(data): ...
  def _process_invoice_validate(data): ...
  def _process_invoice_normalize(data): ...

  # Bad
  def _validate(data): ...
  def _do_normalize(data): ...
  ```

- Boolean variables and properties use `is_`, `has_`, `should_`, or `can_` prefixes. Never `flag` or bare adjectives.
  ```python
  is_active = True       # Good
  has_permissions = True  # Good
  active = True           # Bad
  user_flag = True        # Bad
  ```

- Collections are always **plural nouns**. Singletons are always **singular nouns**. No exceptions.
  ```python
  users = get_all_users()       # list/set/tuple
  user = users[0]               # single item
  user_index = {u.id: u for u in users}  # dict (use _index, _map, or _lookup suffix)
  ```

### 1.2 Module-level Constants

All module-level constants go in a `# --- Constants ---` block directly after imports. Use `Final` from `typing`.

```python
from typing import Final

# --- Constants ---
MAX_RETRY_ATTEMPTS: Final = 5
DEFAULT_TIMEOUT_SECONDS: Final = 30.0
BATCH_SIZE: Final = 200
```

---

## 2. Imports

### 2.1 Ordering (enforced via `isort` with profile `black`)

1. Standard library
2. Third-party packages
3. Internal shared libraries (`vantage.common`, `vantage.utils`)
4. Local application modules

Separate each group with a single blank line.

### 2.2 Absolute Only

Relative imports (`from . import x`) are **banned** outside of `__init__.py` files. Always use the full package path.

### 2.3 No Wildcard Imports — Ever

`from module import *` is forbidden in all files, including scripts, notebooks, and test helpers.

---

## 3. Function Signatures

### 3.1 Argument Limits

- **5 positional arguments max.** If you need more, use a dataclass or TypedDict as a params object.
- After the 2nd positional argument, all remaining args should be keyword-only (use `*`).

```python
# Good
def send_notification(
    user_id: str,
    message: str,
    *,
    channel: NotificationChannel = NotificationChannel.EMAIL,
    priority: Priority = Priority.NORMAL,
    idempotency_key: str | None = None,
) -> NotificationResult: ...

# Bad — too many positional args, easy to mix up
def send_notification(user_id, message, channel, priority, idempotency_key): ...
```

### 3.2 Return Types

Every public function **must** have a return type annotation. `-> None` is required when a function returns nothing. Private functions should have return types but this is not enforced by CI.

### 3.3 No `Optional` — Use Union Syntax

```python
# Good (Python 3.10+)
def get_user(user_id: str) -> User | None: ...

# Tolerated in older codebases
from typing import Optional
def get_user(user_id: str) -> Optional[User]: ...
```

---

## 4. Error Handling

### 4.1 Custom Exception Hierarchy

Every service defines its own exception base class inheriting from a shared `VantageError`.

```python
# Good
class PaymentError(VantageError): ...
class PaymentDeclinedError(PaymentError): ...
class PaymentTimeoutError(PaymentError): ...

# Bad — raising generic exceptions
raise ValueError("payment declined")
raise Exception("timeout")
```

### 4.2 Never Bare `except`

```python
# Forbidden
try:
    do_something()
except:
    pass

# Minimum acceptable
try:
    do_something()
except Exception:
    logger.exception("Unexpected error in do_something")
    raise
```

### 4.3 Catch Narrow, Re-raise Wide

Catch the most specific exception you can handle. If you must re-raise, chain it:

```python
try:
    response = client.post(url, data=payload)
except httpx.TimeoutException as exc:
    raise PaymentTimeoutError(f"Upstream timeout for {url}") from exc
```

---

## 5. Data Structures

### 5.1 Prefer Dataclasses Over Dicts for Structured Data

If a dictionary has a known, stable schema, it should be a `dataclass` or Pydantic `BaseModel`.

```python
# Good
@dataclass(frozen=True, slots=True)
class Coordinate:
    lat: float
    lon: float
    altitude_m: float = 0.0

# Bad
coord = {"lat": 43.65, "lon": -79.38, "altitude_m": 0.0}
```

### 5.2 Frozen by Default

Dataclasses should be `frozen=True` unless mutation is explicitly needed. Add `slots=True` for memory efficiency.

### 5.3 TypedDict for API Boundaries

Use `TypedDict` for JSON payloads that cross service boundaries (API request/response shapes). Use dataclasses for internal domain objects.

---

## 6. String Formatting

### 6.1 f-strings Only

Do not use `%` formatting or `.format()` in new code. The only exception is `logging`, where lazy formatting is acceptable:

```python
logger.info("Processing batch %s with %d items", batch_id, len(items))  # OK in logging
message = f"Processing batch {batch_id} with {len(items)} items"         # everywhere else
```

### 6.2 No String Concatenation with `+`

```python
# Bad
full_name = first_name + " " + last_name

# Good
full_name = f"{first_name} {last_name}"
```

---

## 7. Testing

### 7.1 Test Naming

```
test_<unit>_<scenario>_<expected_outcome>
```

```python
def test_process_invoice_with_missing_line_items_raises_validation_error(): ...
def test_calculate_tax_for_zero_amount_returns_zero(): ...
```

### 7.2 Arrange / Act / Assert

Every test body must follow AAA with a blank line between each section:

```python
def test_create_user_with_valid_data_returns_user():
    # Arrange
    payload = UserCreateRequest(name="Ada Lovelace", email="ada@example.com")

    # Act
    result = user_service.create(payload)

    # Assert
    assert result.name == "Ada Lovelace"
    assert result.id is not None
```

### 7.3 Fixtures Over Setup Methods

Use `pytest` fixtures with the narrowest possible scope. No `unittest.TestCase` subclasses in new code.

### 7.4 One Assert Concept Per Test

Multiple `assert` statements are fine if they verify a **single logical concept**. If you're testing two behaviors, write two tests.

---

## 8. Async Code

### 8.1 Async All the Way

Never call `asyncio.run()` inside library code. Only entry points (CLI, main, test runners) call `asyncio.run()`.

### 8.2 No Sync-in-Async

Blocking calls inside async functions must be offloaded:

```python
# Good
result = await asyncio.to_thread(some_blocking_io)

# Bad — blocks the event loop
result = some_blocking_io()
```

### 8.3 Timeouts Are Mandatory

Every outbound async call (HTTP, DB, queue) must have an explicit timeout. No default timeouts from libraries are trusted.

```python
async with httpx.AsyncClient(timeout=httpx.Timeout(10.0)) as client:
    response = await client.get(url)
```

---

## 9. Logging

### 9.1 Structured Logging

Use `structlog` with bound loggers. Do not use `print()` in any code that is merged to `main`.

```python
import structlog

logger = structlog.get_logger()

logger.info("invoice.processed", invoice_id=inv.id, amount=inv.total, currency=inv.currency)
```

### 9.2 Log Levels

| Level     | Use for                                                  |
|-----------|----------------------------------------------------------|
| `DEBUG`   | Internal state useful only during local development      |
| `INFO`    | Business events: created, processed, completed, sent     |
| `WARNING` | Degraded but recoverable: retries, fallbacks, slow calls |
| `ERROR`   | Failures requiring investigation but not immediate pages  |
| `CRITICAL`| Data loss risk, service-down conditions                   |

---

## 10. Docstrings

### 10.1 When Required

- All public modules, classes, and functions.
- Private functions with non-obvious behavior.
- Not required for simple property accessors, `__init__` with obvious args, or test functions.

### 10.2 Format — Google Style

```python
def calculate_shipping(
    weight_kg: float,
    destination: Address,
    *,
    expedited: bool = False,
) -> ShippingQuote:
    """Calculate shipping cost for a package.

    Uses the carrier rate table for standard shipping. Expedited
    shipping applies a 2.5x multiplier and guarantees next-day
    delivery for domestic addresses.

    Args:
        weight_kg: Package weight. Must be > 0.
        destination: Delivery address with validated postal code.
        expedited: If True, use expedited carrier rates.

    Returns:
        A ShippingQuote with cost, estimated delivery date, and carrier.

    Raises:
        InvalidWeightError: If weight_kg <= 0.
        UnserviceableAddressError: If destination is not in the coverage zone.
    """
```

---

## 11. Miscellaneous Rules

- **Line length:** 99 characters (Black default is 88; we override to 99 in `pyproject.toml`).
- **Trailing commas:** Always on multiline structures. Black enforces this.
- **Comprehensions over `map`/`filter`:** Prefer list/dict/set comprehensions. Use `map` only with a named function, never with a lambda.
- **No mutable default arguments.** Use `None` and assign inside the function body.
- **Pathlib over os.path:** All new file-path code must use `pathlib.Path`.
- **No `type: ignore` without a code:** Always write `# type: ignore[assignment]`, never bare `# type: ignore`.

---

## Tooling

| Tool        | Version | Purpose                |
|-------------|---------|------------------------|
| `black`     | 24.x    | Formatting             |
| `ruff`      | 0.8+    | Linting (replaces flake8, isort, pyupgrade) |
| `mypy`      | 1.13+   | Static type checking (`--strict` mode)      |
| `pytest`    | 8.x     | Test runner            |
| `pre-commit`| 4.x     | Git hook orchestration |

CI will reject any PR that fails `ruff check`, `black --check`, or `mypy --strict`.
