# DESIGN.md — Dhaba Express Brand & UI Design System

This document defines the brand identity for **Dhaba Express** and the visual/UX blueprint for the **Phase 2 Web Frontend** (built on top of FastAPI once the terminal backend is tested and verified).

---

## 1. Brand Identity

- **Brand Name**: Dhaba Express
- **Tagline**: *Hot from the tandoor, tracked in real time.*
- **Personality**: Warm, hospitable, energetic, trustworthy, and unmistakably South Asian—blending classic street-side dhaba warmth with crisp modern backend engineering.
- **Logo**: `assets/logo.svg` — Stylized steaming chai cup & karahi flame emblem in saffron gold, deep teal, and terracotta spice on a warm cream backdrop.

## 2. Color Palette

| Token | Hex | Usage |
| :--- | :--- | :--- |
| `--brand-teal` | `#103431` | Primary brand surface, headers, navigation bar, dark cards |
| `--brand-saffron` | `#E9A825` | Primary CTA buttons, active status highlights, logo flame accent |
| `--brand-spice` | `#C84B31` | Secondary accents, alerts, failed-order badges, spicy indicators |
| `--surface-cream` | `#F9F6EE` | Main page background, warm paper canvas |
| `--surface-card` | `#FFFFFF` | Elevated cards, menu tiles, order rows |
| `--surface-sand` | `#EFE8D8` | Secondary panels, summary strips, code/terminal blocks |
| `--text-primary` | `#162422` | High-contrast body text on light surfaces |
| `--text-muted` | `#556764` | Subtitles, metadata, timestamps |
| `--status-success` | `#1F7A5A` | `delivered` / `paid` badges |
| `--status-warning` | `#D97706` | `placed` / `cooked` / rain delay badges |
| `--status-danger` | `#C84B31` | `failed` / `cancelled` badges |

## 3. Typography

- **Display / Headings**: `Fraunces` or `Plus Jakarta Sans` (Bold, tight tracking) — warm editorial character.
- **Body / UI**: `Inter` (Regular 400, Medium 500, SemiBold 600) — clean readability for menus, prices, and tables.
- **Monospace / Order IDs & Terminal**: `JetBrains Mono` — order numbers (`#001`), Rs totals, live kitchen logs.

## 4. Phase 1 (Terminal UI) Standards

- Clean, readable command prompts (`> `), aligned menu table (`dish` + `Rs price`), clear status lines (`Order 1: 2 x chai, Rs 160`), and friendly error formatting (`Sorry: ...`) with zero raw tracebacks shown to customers.

## 5. Phase 2 (FastAPI + Web Frontend) Blueprint

When transitioning from CLI to Web:

### Backend API Mapping (FastAPI)
| Terminal Command | HTTP Endpoint | Method |
| :--- | :--- | :--- |
| `register` | `/api/auth/register` | `POST` |
| `login` | `/api/auth/login` | `POST` |
| `menu` | `/api/menu` | `GET` |
| `order` | `/api/orders` | `POST` |
| `my-orders` | `/api/orders/me` | `GET` |
| `cancel` | `/api/orders/{id}/cancel` | `POST` |
| `cook` | `/api/kitchen/cook` | `POST` |
| `report` | `/api/reports/summary` | `GET` |

### Key Frontend Views
1. **Menu & Quick Order View**: Visual cards for `Chai`, `Naan`, `Karahi`, and `Biryani` with Rs pricing, cook time badges, quantity stepper (`1–20`), and live cart total.
2. **Live Kitchen Queue Board**: Visualizes the `STOVES=2` concurrency slots in real time (`placed` → `paid` → `cooked` → `delivered` / `failed`), alongside the live Karachi weather badge (`30 min` clear vs. `50 min` rain delay).
3. **Customer Orders Drawer**: Personal order history with one-click **Cancel** button on unpaid (`placed`) orders.
4. **Owner Sales Dashboard**: KPI cards for Total Orders, Delivered Revenue (Rs), Best-Selling Dish, and Status Breakdown, with JSON export.
5. **Auth Modal**: Clean Register/Login modal with password strength indicator (`>= 8` chars) and unified error banner.
