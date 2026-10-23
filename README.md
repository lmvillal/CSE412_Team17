# `CSE412_Team17`- LLM-Agent-Powered Aviation Database
Current Phase: Phase 2 - Midterm Report
---

## Database Architecture
* **Database Name:** `cse412_ourairports`
* **Tables:** `Country`, `Region`, `Airport`, `Runway`, `Frequency`, `Navaid`

---

## Prerequisites

**PostgreSQL (v15 or higher)** installed on operating system.

---

## OS-Specific Local Setup Instructions

### macOS Setup

#### 1. Clone the Repository
```bash
git clone https://github.com/lmvillal/CSE412_Team17.git
cd CSE412_Team17
```

#### 2. Start PostgreSQL Service
```bash
brew services start postgresql@15
```
*(If you're using **Postgres.app**, open the application and click **Start**).*

#### 3. Create & Populate Database
Run these commands from your terminal inside the repository folder:

```bash
# Create database
createdb cse412_ourairports

# Build schema
psql -d cse412_ourairports -f sql/schema.sql

# Load data via staging tables
psql -d cse412_ourairports -f sql/fill_data.sql

# Run test queries
psql -d cse412_ourairports -f sql/queries.sql
```

---

### Windows Setup (these instructions are AI generated)

#### Option A: Using Windows Command Prompt / PowerShell (`psql`)

1. **Clone the Repository:**
   ```powershell
   git clone https://github.com/lmvillal/CSE412_Team17.git
   cd CSE412_Team17
   ```

2. **Ensure PostgreSQL is running** (starts automatically as a Windows Service).

3. **Create Database:**
   ```powershell
   createdb -U postgres cse412_ourairports
   ```

4. **Run SQL Scripts:**
   ```powershell
   psql -U postgres -d cse412_ourairports -f sql/schema.sql
   psql -U postgres -d cse412_ourairports -f sql/fill_data.sql
   psql -U postgres -d cse412_ourairports -f sql/queries.sql
   ```
   *(Note: `psql` may prompt you for your `postgres` user password).*

---

#### Option B: Using GUI (pgAdmin 4 or DBeaver on Windows/Mac)

1. Open **pgAdmin 4** or **DBeaver** and connect to your local PostgreSQL server.
2. Right-click **Databases** $\rightarrow$ **Create** $\rightarrow$ **Database...**
   * **Database Name:** `cse412_ourairports`
3. Open the **Query Tool** on `cse412_ourairports`:
   * Open `sql/schema.sql` and click **Execute (F5)**.
   * Open `sql/fill_data.sql` and click **Execute (F5)**.
   * Open `sql/queries.sql` and click **Execute (F5)** to verify setup.

---

### Linux Ubuntu/Debian Setup (these instructions are AI generated)

#### 1. Clone & Start Service
```bash
git clone https://github.com/lmvillal/CSE412_Team17.git
cd CSE412_Team17

sudo systemctl start postgresql
```

#### 2. Create & Populate Database
```bash
# Create database under postgres user
sudo -u postgres createdb cse412_ourairports

# Build schema and populate
sudo -u postgres psql -d cse412_ourairports -f sql/schema.sql
sudo -u postgres psql -d cse412_ourairports -f sql/fill_data.sql
sudo -u postgres psql -d cse412_ourairports -f sql/queries.sql
```

---

## Verification

After executing `sql/queries.sql`, confirm that all 6 tables return populated row counts matching:
* `Country`: ~249 rows
* `Region`: ~3,987 rows
* `Airport`: ~86,273 rows
* `Runway`: ~48,358 rows
* `Frequency`: ~30,386 rows
* `Navaid`: ~11,008 rows