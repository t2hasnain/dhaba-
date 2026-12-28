// Dhaba Express Online — Upgraded UI with live SSE tracking & staff menu manager (bonus).
// Uses safe DOM helpers (el) everywhere so user text is never injected as HTML.

const $ = (id) => document.getElementById(id);
const FLOW_STEPS = ["placed", "paying", "paid", "cooking", "delivered"];

let token = sessionStorage.getItem("token");
let me = null;
let authMode = "login";
let menu = [];
let spicyFilter = "all";
let searchTimer = null;
let toastTimer = null;
const cart = new Map(); // dish_id -> quantity
const watching = new Set();

// ---------- API & Helpers ----------

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.json !== undefined) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.json);
  }
  const response = await fetch(path, { ...options, headers });
  const data = response.headers.get("content-type")?.includes("json") ? await response.json() : null;
  if (!response.ok) throw new Error(errorText(response.status, data));
  return data;
}

function errorText(status, data) {
  if (status === 401 && token) { logout(); return "Please log in again"; }
  const detail = data?.detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join(" · ");
  }
  return detail || `Error ${status}`;
}

function say(text, kind = "ok") {
  const node = $("message");
  node.textContent = text;
  node.className = `toast ${kind}`;
  node.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { node.hidden = true; }, 4000);
}

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value !== null && value !== undefined && value !== false) {
      node.setAttribute(key, value === true ? "" : value);
    }
  }
  for (const child of children) {
    if (child !== null && child !== undefined && child !== false) node.append(child);
  }
  return node;
}

function dishMonogram(name) {
  return (name || "D").trim().slice(0, 2).toUpperCase();
}

// ---------- Auth ----------

function setAuthMode(mode) {
  authMode = mode;
  const isLogin = mode === "login";
  $("tab-login").classList.toggle("active", isLogin);
  $("tab-login").setAttribute("aria-selected", String(isLogin));
  $("tab-register").classList.toggle("active", !isLogin);
  $("tab-register").setAttribute("aria-selected", String(!isLogin));
  $("auth-heading").textContent = isLogin ? "Welcome back" : "Create your account";
  $("auth-sub").textContent = isLogin
    ? "Sign in to order or manage the kitchen."
    : "Join in seconds and start ordering fresh food.";
  $("auth-submit").textContent = isLogin ? "Log in" : "Create account";
  $("login-form").password.setAttribute("autocomplete", isLogin ? "current-password" : "new-password");
}

$("tab-login").addEventListener("click", () => setAuthMode("login"));
$("tab-register").addEventListener("click", () => setAuthMode("register"));

async function login(username, password) {
  const form = new URLSearchParams({ username, password });
  const data = await api("/auth/token", { method: "POST", body: form });
  token = data.access_token;
  sessionStorage.setItem("token", token);
  await start();
}

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const f = event.target;
  try {
    if (authMode === "register") {
      await api("/auth/register", {
        method: "POST",
        json: { username: f.username.value, password: f.password.value },
      });
      await login(f.username.value, f.password.value);
      say("Account created. Welcome to Dhaba Express!");
    } else {
      await login(f.username.value, f.password.value);
      say("Welcome back!");
    }
    f.reset();
  } catch (error) {
    say(error.message, "error");
  }
});

function logout() {
  token = null;
  me = null;
  cart.clear();
  sessionStorage.removeItem("token");
  show();
}

// ---------- Screens ----------

function show() {
  $("login-box").hidden = !!me;
  $("shop").hidden = !me || me.role !== "customer";
  $("staff").hidden = !me || me.role !== "staff";
  $("who").replaceChildren();
  if (me) {
    $("customer-greeting").textContent = `Welcome, ${me.username} — what are you craving?`;
    $("who").append(
      el("span", { class: "who-pill" }, `${me.username} · ${me.role}`),
      el("button", { type: "button", class: "logout-btn", onclick: logout }, "Log out"),
    );
  }
}

async function start() {
  me = await api("/auth/me");
  show();
  if (me.role === "staff") {
    await Promise.all([loadReport(), loadStaffMenu()]);
  } else {
    await Promise.all([loadMenu(), loadOrders()]);
  }
}

// ---------- Customer: Menu & Filters ----------

async function loadMenu() {
  const params = new URLSearchParams();
  const search = $("search-input").value.trim();
  if (search) params.set("search", search);
  if (spicyFilter === "true" || spicyFilter === "false") params.set("spicy", spicyFilter);
  const query = params.toString() ? `?${params.toString()}` : "";
  menu = await api(`/menu${query}`);
  renderMenu();
}

function renderMenu() {
  $("menu-count").textContent = `${menu.length} ${menu.length === 1 ? "dish" : "dishes"}`;
  if (!menu.length) {
    $("menu").replaceChildren(el("div", { class: "panel muted" }, "No dishes match your filter."));
    drawCart();
    return;
  }
  $("menu").replaceChildren(...menu.map((dish) => {
    const qty = cart.get(dish.id) || 0;
    const action = qty === 0
      ? el("button", { type: "button", class: "btn btn-dark btn-sm btn-block", onclick: () => updateCart(dish.id, 1) }, "+ Add")
      : el("div", { class: "stepper" },
          el("button", { type: "button", onclick: () => updateCart(dish.id, -1), "aria-label": `Remove one ${dish.name}` }, "−"),
          el("span", {}, String(qty)),
          el("button", { type: "button", class: "plus", onclick: () => updateCart(dish.id, 1), "aria-label": `Add one ${dish.name}` }, "+"),
        );

    return el("article", { class: "dish-card" },
      el("div", {},
        el("div", { class: "dish-head" },
          el("div", { class: `dish-icon ${dish.spicy ? "spicy" : "mild"}` }, dishMonogram(dish.name)),
          el("span", { class: `tag ${dish.spicy ? "spicy" : "mild"}` }, dish.spicy ? "Spicy" : "Mild"),
        ),
        el("div", { class: "dish-name" }, dish.name),
        el("div", { class: "dish-price" }, `Rs ${dish.price}`),
      ),
      action,
    );
  }));
  drawCart();
}

$("search-input").addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadMenu().catch((e) => say(e.message, "error")), 180);
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    spicyFilter = chip.dataset.spicy;
    loadMenu().catch((e) => say(e.message, "error"));
  });
});

function updateCart(dishId, delta) {
  const next = Math.min(Math.max((cart.get(dishId) || 0) + delta, 0), 20);
  if (next === 0) cart.delete(dishId);
  else cart.set(dishId, next);
  renderMenu();
}

// ---------- Customer: Cart ----------

function drawCart() {
  let total = 0;
  let itemCount = 0;
  const rows = [];
  for (const [dishId, quantity] of cart) {
    const dish = menu.find((d) => d.id === dishId);
    if (!dish) continue;
    const line = dish.price * quantity;
    total += line;
    itemCount += quantity;
    rows.push(el("li", { class: "cart-item" },
      el("div", { class: "cart-item-info" },
        el("b", {}, dish.name),
        el("span", {}, `${quantity} × Rs ${dish.price}`),
      ),
      el("div", { class: "cart-item-right" },
        el("strong", {}, `Rs ${line}`),
        el("button", { type: "button", class: "remove-btn", onclick: () => updateCart(dishId, -quantity), "aria-label": `Remove ${dish.name}` }, "×"),
      ),
    ));
  }
  $("cart-count").textContent = String(itemCount);
  $("cart").replaceChildren(...(rows.length ? rows : [el("li", { class: "cart-empty" }, "Your cart is empty. Add a dish to get started.")]));
  $("cart-subtotal").textContent = `Rs ${total}`;
  $("cart-total").textContent = `Rs ${total}`;
  $("place-order-btn").disabled = rows.length === 0;
}

$("order-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const items = [...cart].map(([dish_id, quantity]) => ({ dish_id, quantity }));
  const note = event.target.note.value.trim();
  try {
    const order = await api("/orders", {
      method: "POST",
      json: { items, address: event.target.address.value, note: note || null },
    });
    cart.clear();
    renderMenu();
    event.target.note.value = "";
    say(`Order #${order.id} placed — Rs ${order.total}`);
    await loadOrders();
    watch(order.id);
  } catch (error) {
    say(error.message, "error");
  }
});

// ---------- Customer: Orders & Live SSE ----------

function buildTimeline(status) {
  if (status === "failed" || status === "cancelled") {
    return el("p", { class: "muted" }, status === "failed" ? "Payment failed — please try placing a new order." : "This order was cancelled.");
  }
  const activeIdx = FLOW_STEPS.indexOf(status);
  return el("div", { class: "timeline" }, ...FLOW_STEPS.map((step, i) => {
    const cls = i < activeIdx || status === "delivered" ? "step done" : i === activeIdx ? "step active" : "step";
    return el("div", { class: cls }, step);
  }));
}

async function loadOrders() {
  const orders = await api("/orders?limit=10");
  const active = orders.filter((o) => !["delivered", "failed", "cancelled"].includes(o.status));
  $("active-orders-chip").textContent = `${active.length} active`;
  if (!orders.length) {
    $("orders").replaceChildren(el("li", { class: "order-card muted" }, "No orders yet. Pick something from the menu above!"));
    return;
  }
  $("orders").replaceChildren(...orders.map(drawOrder));
  active.forEach((o) => watch(o.id));
}

function drawOrder(order) {
  const items = order.items.map((i) => `${i.quantity}× ${i.dish_name}`).join(" · ");
  const cancel = el("button", { type: "button", class: "btn btn-outline btn-sm", onclick: () => cancelOrder(order.id) }, "Cancel");
  cancel.hidden = order.status !== "placed";
  return el("li", { id: `order-${order.id}`, class: "order-card" },
    el("div", { class: "order-top" },
      el("b", {}, `Order #${order.id} · Rs ${order.total}`),
      el("span", { class: `status ${order.status}` }, order.status),
    ),
    el("div", { class: "order-items" }, items),
    el("div", { class: "timeline-slot" }, buildTimeline(order.status)),
    el("div", { class: "order-bottom" },
      el("span", { class: "minutes" }, order.delivery_minutes ? `Est. delivery: ${order.delivery_minutes} mins` : ""),
      cancel,
    ),
  );
}

$("refresh-btn").addEventListener("click", () => loadOrders().catch((e) => say(e.message, "error")));

async function cancelOrder(orderId) {
  try {
    await api(`/orders/${orderId}/cancel`, { method: "POST" });
    say(`Order #${orderId} cancelled`);
    await loadOrders();
  } catch (error) {
    say(error.message, "error");
  }
}

async function watch(orderId) {
  if (watching.has(orderId)) return;
  watching.add(orderId);
  try {
    const response = await fetch(`/orders/${orderId}/events`, { headers: { Authorization: `Bearer ${token}` } });
    if (!response.ok) return;
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value.replaceAll("\r", "");
      const messages = buffer.split("\n\n");
      buffer = messages.pop();
      for (const message of messages) {
        const data = message.split("\n").filter((l) => l.startsWith("data:")).map((l) => l.slice(5).trim()).join("\n");
        if (data) showStatus(JSON.parse(data));
      }
    }
  } finally {
    watching.delete(orderId);
  }
}

function showStatus(event) {
  const row = $(`order-${event.order_id}`);
  if (!row) return;
  const badge = row.querySelector(".status");
  badge.textContent = event.status;
  badge.className = `status ${event.status}`;
  row.querySelector(".timeline-slot").replaceChildren(buildTimeline(event.status));
  const cancelBtn = row.querySelector("button");
  if (cancelBtn) cancelBtn.hidden = event.status !== "placed";
  if (event.delivery_minutes) {
    row.querySelector(".minutes").textContent = `Est. delivery: ${event.delivery_minutes} mins`;
  }
}

// ---------- Staff: Kitchen, Reports & Menu Manager ----------

$("cook-btn").addEventListener("click", async () => {
  try {
    const result = await api("/kitchen/cook", { method: "POST" });
    $("cook-result").textContent = `${result.waiting} ${result.waiting === 1 ? "order" : "orders"} sent to the kitchen`;
    setTimeout(() => loadReport().catch(() => {}), 1500);
  } catch (error) {
    say(error.message, "error");
  }
});

$("report-btn").addEventListener("click", () => loadReport().catch((e) => say(e.message, "error")));

async function loadReport() {
  const r = await api("/reports/sales");
  const pills = Object.entries(r.by_status).map(([s, n]) => el("span", { class: `status ${s}` }, `${s}: ${n}`));
  $("report").replaceChildren(
    el("div", { class: "kpi-grid" },
      el("div", { class: "kpi" }, el("span", {}, "Total Orders"), el("b", {}, String(r.orders))),
      el("div", { class: "kpi" }, el("span", {}, "Delivered Revenue"), el("b", {}, `Rs ${r.revenue}`)),
      el("div", { class: "kpi" }, el("span", {}, "Best Seller"), el("b", {}, r.best_seller || "—")),
    ),
    el("div", { class: "status-pills" }, ...(pills.length ? pills : [el("span", { class: "muted" }, "No orders yet.")])),
  );
}

$("staff-menu-refresh").addEventListener("click", () => loadStaffMenu().catch((e) => say(e.message, "error")));

$("dish-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const f = event.target;
  try {
    await api("/menu", {
      method: "POST",
      json: { name: f.name.value, price: Number(f.price.value), spicy: f.spicy.checked, available: true },
    });
    f.reset();
    say("Dish added to menu!");
    await loadStaffMenu();
  } catch (error) {
    say(error.message, "error");
  }
});

async function loadStaffMenu() {
  const dishes = await api("/menu/all");
  $("staff-menu").replaceChildren(...dishes.map((dish) => {
    const priceInput = el("input", {
      type: "number", min: "1", max: "50000",
      value: String(dish.price), class: "price-input",
      "aria-label": `${dish.name} price`,
    });
    return el("div", { class: "staff-row" },
      el("div", { class: "staff-row-left" },
        el("b", {}, dish.name),
        el("span", { class: `tag ${dish.spicy ? "spicy" : "mild"}` }, dish.spicy ? "Spicy" : "Mild"),
        el("span", { class: `tag ${dish.available ? "available" : "sold-out"}` }, dish.available ? "Available" : "Sold out"),
      ),
      el("div", { class: "staff-row-right" },
        priceInput,
        el("button", {
          type: "button", class: "btn btn-outline btn-sm",
          onclick: async () => {
            try {
              await api(`/menu/${dish.id}`, { method: "PATCH", json: { price: Number(priceInput.value) } });
              say(`Updated ${dish.name} price to Rs ${priceInput.value}`);
              await loadStaffMenu();
            } catch (error) { say(error.message, "error"); }
          },
        }, "Save Rs"),
        el("button", {
          type: "button", class: "btn btn-dark btn-sm",
          onclick: async () => {
            try {
              await api(`/menu/${dish.id}`, { method: "PATCH", json: { available: !dish.available } });
              say(`${dish.name} marked ${dish.available ? "sold out" : "available"}`);
              await loadStaffMenu();
            } catch (error) { say(error.message, "error"); }
          },
        }, dish.available ? "Mark sold out" : "Mark available"),
      ),
    );
  }));
}

// ---------- Boot ----------
if (token) start().catch(() => logout());
else show();
