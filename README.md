cat > README.md <<'MD'
# Access Control / IDOR (BOLA) — One-Pager

**TL;DR**: IDOR (a.k.a. Broken Object Level Authorization / BOLA) happens when an app exposes a resource identifier (e.g., `/orders/2`) but **does not verify the requester is authorized** to access that exact resource. Fix it with **resource-scoped authorization** (owner/tenant checks), **deny-by-default**, and **least privilege**.

---

## 1) What is IDOR/BOLA?
- **Definition**: Direct object access without verifying ownership/context.
- **Common vectors**:
  - Numeric IDs in URLs (`/users/42`)
  - Guessable UUIDs without checks
  - Missing tenant scoping in multi-tenant apps
  - “Admin-only” fields enforced in UI but not server-side
- **Impact**: Confidential data exposure, unauthorized actions, lateral access across tenants.

---

## 2) Threat Model (abuse stories)
- *As a logged-in user, I can change the URL from `/orders/3` to `/orders/2` and retrieve **another user’s order***.
- *I can list all invoices by iterating IDs if the API returns 200/404 inconsistently (oracle).* 
- *As tenant A, I can add `?tenant=beta` or ID `beta-*` and read/write tenant B’s data if no server-side tenant filters exist.*

---

## 3) Detection Heuristics (checklist)
- **Resource handlers** (GET/PUT/PATCH/DELETE on `/resource/:id`):
  - [ ] Do we **load the resource** and **verify**: `resource.owner == current_user.id`?
  - [ ] In multi-tenant systems: `resource.tenant_id == current_user.tenant_id`?
  - [ ] On **list endpoints**: server-side filters `WHERE tenant_id = :tenant AND owner_id = :user`?
  - [ ] Are **indirect IDs** used (opaque references) when feasible?
  - [ ] Do we return **404** for unauthorized (not 403), to avoid resource existence leaks?
  - [ ] Are authorizations **enforced server-side** (never trust the UI)?

---

## 4) Code Smells (red flags)
- Direct DB fetch by ID with no post-fetch authorization check.
- Filtering by user/tenant done only **client-side**.
- Admin-only fields hidden in UI but not blocked server-side.
- Multi-tenant queries missing `tenant_id` filter.
- Over-broad RBAC (“user” role can access any ID).

---

## 5) Fix Patterns (copy-pasteable)
**A. Resource-Scoped Authorization**
```pseudo
resource = repo.get_by_id(id)
if not resource: return 404
if resource.owner_id != user.id: return 404  # conceal existence
if resource.tenant_id != user.tenant_id: return 404
return resource
