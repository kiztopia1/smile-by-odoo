# Dental Clinic (Odoo 17)

Custom Odoo application for a small dental practice: patients (extended contacts), operatories, appointments (with Calendar sync), treatment plans with FDI tooth references, and quotation creation via Sales.

## Requirements

- Odoo 17 (this repo)
- PostgreSQL reachable with the credentials in [`odoo.conf`](../odoo.conf)

### PostgreSQL “connection refused” on localhost:5432

Odoo expects Postgres on `localhost:5432` (see `db_host` / `db_port` in [`odoo.conf`](../odoo.conf)). If nothing is listening there, start the database from this repo:

```bash
docker compose up -d db
```

Wait a few seconds, then run Odoo again. If the `odoo_dental` database does not exist yet, create it (command in the next section).

## Database

[`odoo.conf`](../odoo.conf) is set to use database `odoo_dental`. Create it if it does not exist, for example with Docker:

```bash
docker compose exec db psql -U odoo -d odoo_bookstore -c "CREATE DATABASE odoo_dental;"
```

Or use the Odoo **Manage databases** screen to create `odoo_dental`.

## Install (with demo data)

From the project root:

```bash
./run_odoo.sh -d odoo_dental -i dental_clinic --stop-after-init
```

Omit `--without-demo` so Odoo loads module demo data. To install without demos: add `--without-demo=all`.

Then start the server:

```bash
./run_odoo.sh -d odoo_dental
```

Open `http://localhost:8069` and log in with the administrator user for that database (set when the database is first created).

> **Note:** The module adds the **Dental / Manager** group to the admin user so the Dental app is visible immediately.

## Demo script (resume / screenshots)

1. **Dental → Appointments** — Calendar and list show demo visits; open one to see chatter and states (Confirm, Done, No-show, Cancel).
2. **Calendar** (main app) — Confirmed appointments appear as meetings linked from Dental.
3. **Contacts** — Open **Alex Patient** or **Jordan Patient**; use the **Dental** tab (check **Dental patient** to show clinical fields).
4. **Dental → Treatment plans** — Open the demo plan; review lines (FDI tooth `36`, procedures). Click **Create quotation**; confirm filter options; open the generated **Sales** order.
5. **Dental → Configuration → Procedures / Operatories** — Reference data for the vertical.
6. **Inventory / Products** — Find **Nitrile gloves (box)** under category **Dental supplies → Disposables**; optionally set on-hand quantity for inventory exercises.

## Technical overview

| Model | Role |
|--------|------|
| `dental.tooth` | Permanent teeth FDI codes (11–48), loaded at install |
| `dental.procedure` | Procedure catalog, optional `product.product` for invoicing |
| `dental.operatory` | Chair / room; used for overlap checks and calendar color |
| `dental.appointment` | Scheduling; syncs `calendar.event`; operatory overlap constraint |
| `dental.treatment.plan` / `dental.treatment.line` | Clinical plan → wizard → `sale.order` |

Security: **Dental / User** and **Dental / Manager** (inherits salesman / manager as appropriate).
