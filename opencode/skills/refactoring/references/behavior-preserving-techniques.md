# Behavior-Preserving Techniques

Each technique changes structure while preserving observable behavior. Examples are illustrative pseudocode; adapt them to the language's idiom.

## Rules for every technique
- Observable behavior includes return values, errors and their types/messages, side-effect order, logs/metrics, formats, and timing assumptions callers rely on.
- Do not change public names, serialized formats, persisted data, or config keys without approval.
- Preserve evaluation order and count; do not introduce or remove exceptions or side effects.
- Run focused tests after each technique and inspect the diff. Do not batch several techniques into one large step.

## 1. Extract Function
**Use when:** a block does one identifiable job. **Preconditions:** no control flow escapes the block; locals are passed explicitly; evaluation and exception order stay the same.
```python
# before
def place_order(cart, user):
    for item in cart.items:
        if item.stock < item.qty: raise OutOfStock(item.id)
    charge(user, total(cart))
# after
def check_stock(cart):
    for item in cart.items:
        if item.stock < item.qty: raise OutOfStock(item.id)
def place_order(cart, user):
    check_stock(cart)
    charge(user, total(cart))
```
**Watch:** keep exception type, message, and order; do not turn lazy or short-circuited expressions into eager ones.

## 2. Extract Variable
**Use when:** naming an expression explains intent or removes repetition. **Preconditions:** evaluate at the same path point; keep short-circuit behavior.
```python
# before
if order.total > 100 and order.customer.tier == "gold":
    apply_discount(order)
# after
is_large_gold_order = order.total > 100 and order.customer.tier == "gold"
if is_large_gold_order:
    apply_discount(order)
```
**Watch:** do not hoist evaluation above a mutation or guard that prevents an exception.

## 3. Inline
**Use when:** a helper or temporary is trivial, poorly named, or used once and adds noise. **Preconditions:** not public, overridden, mocked, or dynamically looked up; inlining does not duplicate side effects.
```python
# before
def is_eligible(user):
    return user.active and user.age >= 18
if is_eligible(user):
    notify(user)
# after
if user.active and user.age >= 18:
    notify(user)
```
**Watch:** tests or callers may patch or subclass the helper in dynamic languages; then keep it.

## 4. Rename
**Use when:** a name is misleading or inconsistent. **Preconditions:** all references are updated, including exports, string keys, serialization, config, docs, and tests; public API renames need approval.
```python
# before
def calc(o, r):
    return o.subtotal * (1 + r)
# after
def calculate_total(subtotal, tax_rate):
    return subtotal * (1 + tax_rate)
```
**Watch:** use tool-assisted rename where possible; never rename DB columns, JSON fields, URLs, env vars, or events as "cleanup".

## 5. Move
**Use when:** a function or field belongs with the data it operates on. **Preconditions:** update callers atomically; preserve visibility, imports, receiver semantics, overrides; avoid circular dependencies.
```python
# before
class Order:
    def formatted_address(self):
        return f"{self.street}, {self.city}"
# after
class Address:
    def format(self):
        return f"{self.street}, {self.city}"
class Order:
    def formatted_address(self):
        return self.address.format()
```
**Watch:** keep a delegating method temporarily for old callers/tests; keep persisted formats and mappings unchanged.

## 6. Extract Class
**Use when:** a cohesive subset of fields and methods changes together and the host class has low cohesion. **Preconditions:** new invariants are explicit; equality, hashing, serialization, and ORM mapping are preserved.
```python
# before
class Order:
    customer_name: str
    customer_email: str
    shipping_street: str
    shipping_city: str
# after
class Address:
    street: str
    city: str
class Order:
    customer: Customer
    address: Address
```
**Watch:** do not change wire/DB shape as a side effect; map explicitly if external representation must stay identical.

## 7. Extract Interface
**Use when:** multiple implementations exist, a test substitute is needed, or clients should depend on a narrower contract. **Preconditions:** preserve names, return types, and error behavior; keep public compatibility.
```python
# before
class EmailSender:
    def send(self, to, body):
        ...
# after
class Sender:  # interface, protocol, or abstract base
    def send(self, to, body):
        raise NotImplementedError
class EmailSender(Sender):
    def send(self, to, body):
        ...
```
**Watch:** runtime type checks, dependency wiring, and serialization may assume the concrete class; skip the interface if it adds no seam value.

## 8. Replace Conditional with Polymorphism
**Use when:** the same type-based conditional repeats or variants add behavior to multiple operations. **Preconditions:** finite known variants; callers use a stable interface; construction maps external names identically.
```python
# before
def shipping_cost(method, weight):
    if method == "standard": return weight * 1.0
    if method == "express": return weight * 2.5 + 5
    raise ValueError(f"unknown method: {method}")
# after
class Standard:
    def cost(self, weight): return weight * 1.0
class Express:
    def cost(self, weight): return weight * 2.5 + 5
# factory maps "standard"/"express" to classes and raises ValueError otherwise
```
**Watch:** a single simple conditional is often clearer than a hierarchy; preserve persisted/config variant names.

## 9. Introduce Parameter Object
**Use when:** a recurring group of parameters travels together or a long parameter list is hard to read. **Preconditions:** validation order/errors, mutability, aliasing, and public signatures stay unchanged or approved.
```python
# before
def book(room_id, start, end, guests, user_id):
    ...
# after
@dataclass(frozen=True)
class BookingRequest:
    room_id: str
    start: datetime
    end: datetime
    guests: int
    user_id: str
def book(request: BookingRequest):
    ...
```
**Watch:** validate in the same place/time so errors surface identically; do not bundle unrelated optional flags.

## 10. Separate Query from Modifier
**Use when:** a function both returns a value and changes state, especially a "get" with hidden writes. **Preconditions:** callers choose query vs command explicitly; atomicity and concurrency semantics remain safe.
```python
# before
def get_customer(customer_id):
    if customer_id not in db:
        db[customer_id] = Customer(customer_id)  # hidden write
    return db[customer_id]
# after
def find_customer(customer_id):
    return db.get(customer_id)
def get_or_create_customer(customer_id):
    customer = find_customer(customer_id)
    if customer is None:
        customer = db.setdefault(customer_id, Customer(customer_id))
    return customer
```
**Watch:** splitting can introduce check-then-act races; keep an atomic combined command and preserve load-bearing side effects such as cache fill or audit logs.

## 11. Encapsulate Collection
**Use when:** a collection field is exposed directly and callers can bypass invariants or hold internal references. **Preconditions:** find every read/mutation site; preserve order, duplicates, null behavior, and return-type expectations.
```python
# before
class Team:
    def __init__(self):
        self.members = []
# after
class Team:
    def __init__(self):
        self._members = []
    def members(self):
        return tuple(self._members)
    def add_member(self, member):
        self._members.append(member)
```
**Watch:** do not add new invariants such as de-duplication unless they already held; copies cost time/memory and change identity semantics.

## 12. Extract Adapter
**Use when:** business logic is entangled with a third-party, infrastructure, or legacy API. **Preconditions:** preserve observable timeout, retry, error mapping, auth, and logging behavior; adapt only the needed boundary.
```python
# before
def notify(user):
    vendor_client.send_message(recipient=user.email, body="Your order shipped", timeout=5)
# after
class Notifier:
    def send(self, to, text):
        raise NotImplementedError
class VendorNotifier(Notifier):
    def __init__(self, client): self._client = client
    def send(self, to, text):
        self._client.send_message(recipient=to, body=text, timeout=5)
def notify(notifier, user):
    notifier.send(user.email, "Your order shipped")
```
**Watch:** do not leak vendor objects or exceptions unless callers depend on them; map errors deliberately and skip the adapter if it adds no isolation or test value.

## Common mistakes
- Mixing a bug fix or feature into a technique step; split it out.
- Extracting helpers that need many flags or parameters, moving complexity rather than reducing it.
- Changing evaluation order, error behavior, logging, or defaults while "cleaning up".
- Renaming public or serialized identifiers without approval.
- Refactoring without testing between steps, so a regression cannot be attributed to one step.
