# TESTING.md — CarryBridge MVP Test Guide

## Test Suite Overview

| File | Tests | Coverage |
|------|-------|----------|
| `test_auth.py` | 9 | Register, login, logout, validation, duplicate email |
| `test_trips.py` | 9 | CRUD, access control (403), 404, auth gate |
| `test_packages.py` | 9 | CRUD, access control (403), 404, auth gate |
| `test_bookings.py` | 10 | Full state machine, duplicate prevention, role enforcement, access control |
| **Total** | **37** | All pass ✅ |

All tests use an **isolated in-memory-equivalent SQLite DB** (`instance/test_carrybridge.db`) that is created fresh and deleted after each test session.

---

## Prerequisites

```
Python 3.11+ installed
Virtual environment activated
```

---

## 1. Windows (Local Dev)

```powershell
# From project root
cd d:\Projects\carrybridge-mvp

# Activate venv
venv\Scripts\activate

# Install dependencies (if not already done)
pip install -r requirements.txt

# Run all tests
python -m pytest tests/ -v

# Run with warning suppression (already configured in pytest.ini)
python -m pytest tests/ -v

# Run a single test file
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_trips.py -v
python -m pytest tests/test_packages.py -v
python -m pytest tests/test_bookings.py -v

# Run a single test by name
python -m pytest tests/test_bookings.py::test_traveler_can_mark_completed -v

# Show test output (stdout) even on pass
python -m pytest tests/ -v -s
```

**Expected result:**
```
37 passed in ~15s
```

---

## 2. VMware Ubuntu VM (Linux)

```bash
# From project root
source venv/bin/activate   # or: python3 -m venv venv && source venv/bin/activate

pip install -r requirements.txt

python -m pytest tests/ -v
```

---

## 3. Inside Docker Container

```bash
# Option A: run tests inside a running container
docker compose up -d
docker compose exec web python -m pytest tests/ -v

# NOTE: tests/ is excluded from the Docker image (.dockerignore).
# For CI/testing in Docker, use a separate test stage or mount the tests directory:

docker run --rm \
  -v $(pwd)/tests:/app/tests \
  -v $(pwd)/pytest.ini:/app/pytest.ini \
  carrybridge-mvp python -m pytest tests/ -v
```

> ⚠️ The production Docker image excludes `tests/` to keep the image lean.
> For a dedicated test image, remove `tests/` from `.dockerignore` temporarily.

---

## 4. What Each Test Covers

### `test_auth.py`
| Test | What It Verifies |
|------|-----------------|
| `test_register_success` | New user can register |
| `test_register_duplicate_email` | Duplicate email rejected |
| `test_register_password_mismatch` | Password mismatch rejected |
| `test_register_short_password` | Short password rejected (<6 chars) |
| `test_login_success` | Valid credentials accepted |
| `test_login_wrong_password` | Wrong password rejected |
| `test_login_unknown_email` | Unknown email rejected |
| `test_logout` | Logout clears session |
| `test_logout_requires_login` | Unauthenticated logout → 302 redirect |

### `test_trips.py`
| Test | What It Verifies |
|------|-----------------|
| `test_trip_list_public` | Public can browse trips |
| `test_create_trip_requires_login` | Unauthenticated → 302 |
| `test_create_trip_success` | Trip created and listed |
| `test_trip_detail` | Detail page loads |
| `test_edit_own_trip` | Owner can edit |
| `test_cannot_edit_others_trip` | Non-owner gets 403 |
| `test_delete_own_trip` | Owner can delete |
| `test_cannot_delete_others_trip` | Non-owner gets 403 |
| `test_trip_not_found` | Missing trip → 404 |

### `test_packages.py`
| Test | What It Verifies |
|------|-----------------|
| `test_package_list_public` | Public can browse packages |
| `test_create_package_requires_login` | Unauthenticated → 302 |
| `test_create_package_success` | Package created and listed |
| `test_package_detail` | Detail page loads |
| `test_edit_own_package` | Owner can edit |
| `test_cannot_edit_others_package` | Non-owner gets 403 |
| `test_delete_own_package` | Owner can delete |
| `test_cannot_delete_others_package` | Non-owner gets 403 |
| `test_package_not_found` | Missing package → 404 |

### `test_bookings.py`
| Test | What It Verifies |
|------|-----------------|
| `test_sender_can_create_booking` | Sender books a matching trip |
| `test_prevent_duplicate_booking` | Duplicate booking rejected |
| `test_non_sender_cannot_book` | Traveller cannot book their own trip |
| `test_traveler_can_accept_booking` | Traveller accepts pending booking |
| `test_traveler_can_reject_booking` | Traveller rejects pending booking |
| `test_traveler_can_mark_completed` | Traveller marks delivery complete |
| `test_sender_can_cancel_booking` | Sender cancels pending/accepted booking |
| `test_invalid_status_transition` | Sender cannot accept (traveller-only action) |
| `test_booking_detail_accessible_to_parties` | Parties can view booking detail |
| `test_booking_detail_denied_to_stranger` | Third party gets 403 |

---

## 5. Known Warnings (Non-Fatal)

The Python 3.12 sqlite3 module raises `DeprecationWarning: The default date converter is deprecated`. These are suppressed in `pytest.ini` and **do not affect functionality** — dates in this app are stored and queried as plain text strings via `date('now')` SQL expressions.

---

## 6. Manual Smoke Test (CN8828 Demo Scenario)

After `python run.py` or `docker compose up -d`, open **http://localhost:5000** and:

1. Register as **Alice** → Post a trip: `New York → London`, `2099-08-15`, 10kg, $8/kg
2. Logout → Register as **Bob** → Post a package: `Birthday Book`, `New York → London`, 1.5kg, deadline `2099-09-01`, $20
3. On the package detail page → **Matching Traveller Routes** → click **Request This Route Match**
4. As Bob → **My Matches** → status shows **PENDING**
5. Login as Alice → **My Matches** → **Accept** → status becomes **ACCEPTED**
6. Alice → **Confirm Delivered** → status becomes **COMPLETED**
