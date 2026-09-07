import pyodbc
import random
import uuid
import argparse
from datetime import date, timedelta


# ============================================================
# CONFIGURATION
# ============================================================


# Change this if your SQL Server instance is different.
CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=BankingCopilot;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

random.seed(42)


# ============================================================
# MASTER DATA
# ============================================================

FIRST_NAMES = [
    "Aarav", "Aditi", "Arjun", "Ananya", "Aditya",
    "Ishaan", "Isha", "Kabir", "Karan", "Kiara",
    "Meera", "Neha", "Nikhil", "Priya", "Rahul",
    "Rajesh", "Rohan", "Riya", "Sahil", "Sanjay",
    "Shreya", "Sneha", "Tanvi", "Varun", "Vikram",
    "Yash", "Zoya", "Pooja", "Manish", "Akash"
]

LAST_NAMES = [
    "Shah", "Mehta", "Patel", "Desai", "Joshi",
    "Kulkarni", "Gawde", "Iyer", "Nair", "Reddy",
    "Malhotra", "Kapoor", "Verma", "Gupta", "Agarwal",
    "Sharma", "Singh", "Chopra", "Bhat", "Rao"
]

BRANCHES = [
    ("BR001", "Mumbai Fort", "Mumbai", "West", "Corporate"),
    ("BR002", "Mumbai Andheri", "Mumbai", "West", "Retail"),
    ("BR003", "Mumbai Powai", "Mumbai", "West", "Retail"),
    ("BR004", "Mumbai BKC", "Mumbai", "West", "Corporate"),
    ("BR005", "Pune Central", "Pune", "West", "Corporate"),
    ("BR006", "Pune Hinjewadi", "Pune", "West", "Retail"),
    ("BR007", "Nashik Main", "Nashik", "West", "Retail"),

    ("BR008", "Delhi Connaught", "Delhi", "North", "Corporate"),
    ("BR009", "Delhi Gurgaon", "Delhi", "North", "Corporate"),
    ("BR010", "Noida Sector 18", "Noida", "North", "Retail"),
    ("BR011", "Jaipur Central", "Jaipur", "North", "Retail"),
    ("BR012", "Chandigarh Main", "Chandigarh", "North", "Corporate"),

    ("BR013", "Bangalore MG Road", "Bangalore", "South", "Corporate"),
    ("BR014", "Bangalore Whitefield", "Bangalore", "South", "Corporate"),
    ("BR015", "Bangalore Koramangala", "Bangalore", "South", "Retail"),
    ("BR016", "Chennai T Nagar", "Chennai", "South", "Retail"),
    ("BR017", "Chennai OMR", "Chennai", "South", "Corporate"),
    ("BR018", "Hyderabad Banjara", "Hyderabad", "South", "Corporate"),
    ("BR019", "Hyderabad Hitech", "Hyderabad", "South", "Retail"),

    ("BR020", "Kolkata Park Street", "Kolkata", "East", "Corporate"),
    ("BR021", "Kolkata Salt Lake", "Kolkata", "East", "Retail"),
    ("BR022", "Bhubaneswar Main", "Bhubaneswar", "East", "Retail"),
    ("BR023", "Patna Central", "Patna", "East", "Retail"),

    ("BR024", "Ahmedabad SG Highway", "Ahmedabad", "West", "Corporate"),
    ("BR025", "Surat Central", "Surat", "West", "Retail"),
    ("BR026", "Indore Main", "Indore", "West", "Retail"),

    ("BR027", "Lucknow Central", "Lucknow", "North", "Retail"),
    ("BR028", "Kanpur Main", "Kanpur", "North", "Retail"),
    ("BR029", "Coimbatore Main", "Coimbatore", "South", "Retail"),
    ("BR030", "Visakhapatnam Main", "Visakhapatnam", "South", "Retail"),
]

SEGMENTS = [
    "Retail",
    "SME",
    "Corporate"
]

RISK_RATINGS = [
    "Low",
    "Medium",
    "High"
]

LOAN_PRODUCTS = [
    "Home Loan",
    "Business Loan",
    "Personal Loan",
    "Auto Loan",
    "Education Loan"
]

DEPOSIT_PRODUCTS = [
    "Savings Account",
    "Current Account",
    "Fixed Deposit",
    "Recurring Deposit"
]

TRANSACTION_TYPES = [
    "Credit",
    "Debit"
]

CHANNELS = [
    "Online",
    "Branch",
    "ATM",
    "Mobile",
    "UPI"
]

CATEGORIES = [
    "Salary",
    "Transfer",
    "Bill Payment",
    "Purchase",
    "Cash Withdrawal",
    "Investment",
    "Loan EMI"
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def random_date(start_date, end_date):
    delta = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, delta))


def random_name():
    return random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)


def generate_id(prefix):
    return prefix + uuid.uuid4().hex[:12].upper()


def connect():
    return pyodbc.connect(CONNECTION_STRING)


# ============================================================
# CREATE BRANCHES
# ============================================================

def create_branches(cursor):

    sql = """
        INSERT INTO DimBranch
        (BranchID, BranchName, City, Region, BranchType)
        VALUES (?, ?, ?, ?, ?)
    """

    cursor.executemany(sql, BRANCHES)

    print(f"Inserted {len(BRANCHES)} branches.")


# ============================================================
# CREATE CUSTOMERS
# ============================================================

def create_customers(cursor, count=10000):

    sql = """
        INSERT INTO DimCustomer
        (
            CustomerID,
            CustomerName,
            Segment,
            BranchID,
            Region,
            City,
            RiskRating,
            CreditScore,
            RelationshipStartDate,
            CustomerStatus
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    customers = []

    branch_lookup = {
        b[0]: {
            "name": b[1],
            "city": b[2],
            "region": b[3],
            "type": b[4]
        }
        for b in BRANCHES
    }

    for i in range(1, count + 1):

        branch = random.choice(BRANCHES)
        branch_id = branch[0]

        branch_info = branch_lookup[branch_id]

        segment = random.choices(
            SEGMENTS,
            weights=[60, 25, 15]
        )[0]

        risk = random.choices(
            RISK_RATINGS,
            weights=[60, 30, 10]
        )[0]

        if risk == "Low":
            credit_score = random.randint(750, 850)
        elif risk == "Medium":
            credit_score = random.randint(650, 749)
        else:
            credit_score = random.randint(500, 649)

        relationship_start = random_date(
            date(2015, 1, 1),
            date(2025, 12, 31)
        )

        customer_status = random.choices(
            ["Active", "Inactive"],
            weights=[95, 5]
        )[0]

        customers.append((
            f"C{i:05d}",
            random_name(),
            segment,
            branch_id,
            branch_info["region"],
            branch_info["city"],
            risk,
            credit_score,
            relationship_start,
            customer_status
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, customers)

    print(f"Inserted {len(customers)} customers.")

    return [row[0] for row in customers]


# ============================================================
# CREATE LOANS
# ============================================================

def create_loans(cursor, customer_ids, count=15000):

    sql = """
        INSERT INTO FactLoan
        (
            LoanID,
            CustomerID,
            LoanDate,
            Product,
            LoanAmount,
            OutstandingAmount,
            InterestRate,
            TenureMonths,
            LoanStatus,
            DaysPastDue
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    loans = []

    today = date.today()
    start_date = today - timedelta(days=900)

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        product = random.choice(LOAN_PRODUCTS)

        loan_date = random_date(start_date, today)

        if product == "Home Loan":
            loan_amount = random.randint(30, 150) * 100000
            interest_rate = round(random.uniform(7.5, 9.5), 2)
            tenure = random.choice([120, 180, 240, 300])
        elif product == "Business Loan":
            loan_amount = random.randint(20, 100) * 100000
            interest_rate = round(random.uniform(8.5, 12.0), 2)
            tenure = random.choice([36, 60, 84])
        elif product == "Personal Loan":
            loan_amount = random.randint(2, 25) * 100000
            interest_rate = round(random.uniform(10.0, 16.0), 2)
            tenure = random.choice([24, 36, 48, 60])
        elif product == "Auto Loan":
            loan_amount = random.randint(5, 40) * 100000
            interest_rate = round(random.uniform(8.0, 11.0), 2)
            tenure = random.choice([36, 48, 60, 72])
        else:
            loan_amount = random.randint(2, 20) * 100000
            interest_rate = round(random.uniform(7.0, 10.0), 2)
            tenure = random.choice([36, 48, 60])

        outstanding_ratio = random.uniform(0.25, 0.95)

        outstanding = round(
            loan_amount * outstanding_ratio,
            2
        )

        status = random.choices(
            ["Active", "Closed", "Defaulted"],
            weights=[82, 15, 3]
        )[0]

        if status == "Closed":
            outstanding = 0
            dpd = 0

        elif status == "Defaulted":
            dpd = random.randint(90, 360)

        else:
            dpd = random.choices(
                [0, 15, 30, 60, 90],
                weights=[85, 7, 4, 3, 1]
            )[0]

        loans.append((
            generate_id("L"),
            customer_id,
            loan_date,
            product,
            loan_amount,
            outstanding,
            interest_rate,
            tenure,
            status,
            dpd
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, loans)

    print(f"Inserted {len(loans)} loans.")


# ============================================================
# CREATE DEPOSITS
# ============================================================

def create_deposits(cursor, customer_ids, count=10000):

    sql = """
        INSERT INTO FactDeposit
        (
            DepositID,
            CustomerID,
            DepositDate,
            Product,
            Balance,
            InterestRate,
            MaturityDate,
            Status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    deposits = []

    today = date.today()
    start_date = today - timedelta(days=900)

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        product = random.choice(DEPOSIT_PRODUCTS)

        deposit_date = random_date(start_date, today)

        if product == "Savings Account":
            balance = random.randint(5, 100) * 10000
            interest_rate = round(random.uniform(2.5, 4.0), 2)
            maturity_date = None

        elif product == "Current Account":
            balance = random.randint(10, 200) * 10000
            interest_rate = 0
            maturity_date = None

        elif product == "Fixed Deposit":
            balance = random.randint(20, 300) * 10000
            interest_rate = round(random.uniform(6.0, 7.5), 2)
            maturity_date = deposit_date + timedelta(
                days=random.choice([180, 365, 730, 1095])
            )

        else:
            balance = random.randint(5, 100) * 10000
            interest_rate = round(random.uniform(5.5, 7.0), 2)
            maturity_date = deposit_date + timedelta(days=365)

        status = random.choices(
            ["Active", "Closed"],
            weights=[90, 10]
        )[0]

        deposits.append((
            generate_id("D"),
            customer_id,
            deposit_date,
            product,
            balance,
            interest_rate,
            maturity_date,
            status
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, deposits)

    print(f"Inserted {len(deposits)} deposits.")


# ============================================================
# CREATE TRANSACTIONS
# ============================================================

def create_transactions(cursor, customer_ids, count=100000):

    sql = """
        INSERT INTO FactTransaction
        (
            TransactionID,
            CustomerID,
            TransactionDate,
            TransactionType,
            Amount,
            Channel,
            BranchID,
            Category
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    transactions = []

    today = date.today()
    start_date = today - timedelta(days=365)

    customer_branch = {}

    # Fetch customer -> branch mapping
    cursor.execute("""
        SELECT CustomerID, BranchID
        FROM DimCustomer
    """)

    for row in cursor.fetchall():
        customer_branch[row[0]] = row[1]

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        transaction_type = random.choice(
            TRANSACTION_TYPES
        )

        channel = random.choice(CHANNELS)

        category = random.choice(CATEGORIES)

        transaction_date = random_date(
            start_date,
            today
        )

        if category == "Salary":
            amount = random.randint(30000, 200000)

        elif category == "Loan EMI":
            amount = random.randint(5000, 100000)

        elif category == "Purchase":
            amount = random.randint(500, 50000)

        elif category == "Investment":
            amount = random.randint(5000, 200000)

        elif category == "Cash Withdrawal":
            amount = random.randint(1000, 50000)

        else:
            amount = random.randint(1000, 500000)

        transactions.append((
            generate_id("TX"),
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            channel,
            customer_branch[customer_id],
            category
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, transactions)

    print(f"Inserted {len(transactions)} transactions.")


# ============================================================
# DAILY DATA
# ============================================================

def generate_daily_data(cursor):

    today = date.today()

    # Get existing customers
    cursor.execute("""
        SELECT CustomerID
        FROM DimCustomer
        WHERE CustomerStatus = 'Active'
    """)

    customer_ids = [row[0] for row in cursor.fetchall()]

    if not customer_ids:
        print("No customers found.")
        return

    # --------------------------------------------------------
    # Daily transactions
    # --------------------------------------------------------

    daily_transaction_count = random.randint(500, 1500)

    create_daily_transactions(
        cursor,
        customer_ids,
        daily_transaction_count,
        today
    )

    # --------------------------------------------------------
    # Small number of new loans
    # --------------------------------------------------------

    daily_loan_count = random.randint(2, 8)

    create_daily_loans(
        cursor,
        customer_ids,
        daily_loan_count,
        today
    )

    # --------------------------------------------------------
    # Small number of new deposits
    # --------------------------------------------------------

    daily_deposit_count = random.randint(2, 8)

    create_daily_deposits(
        cursor,
        customer_ids,
        daily_deposit_count,
        today
    )

    print()
    print("Daily data generation completed.")


def create_daily_transactions(
    cursor,
    customer_ids,
    count,
    transaction_date
):

    sql = """
        INSERT INTO FactTransaction
        (
            TransactionID,
            CustomerID,
            TransactionDate,
            TransactionType,
            Amount,
            Channel,
            BranchID,
            Category
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    cursor.execute("""
        SELECT CustomerID, BranchID
        FROM DimCustomer
    """)

    customer_branch = {
        row[0]: row[1]
        for row in cursor.fetchall()
    }

    transactions = []

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        category = random.choice(CATEGORIES)

        if category == "Salary":
            amount = random.randint(30000, 200000)
        elif category == "Loan EMI":
            amount = random.randint(5000, 100000)
        elif category == "Purchase":
            amount = random.randint(500, 50000)
        elif category == "Investment":
            amount = random.randint(5000, 200000)
        else:
            amount = random.randint(1000, 300000)

        transactions.append((
            generate_id("TX"),
            customer_id,
            transaction_date,
            random.choice(TRANSACTION_TYPES),
            amount,
            random.choice(CHANNELS),
            customer_branch[customer_id],
            category
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, transactions)

    print(f"Added {count} daily transactions.")


def create_daily_loans(
    cursor,
    customer_ids,
    count,
    loan_date
):

    sql = """
        INSERT INTO FactLoan
        (
            LoanID,
            CustomerID,
            LoanDate,
            Product,
            LoanAmount,
            OutstandingAmount,
            InterestRate,
            TenureMonths,
            LoanStatus,
            DaysPastDue
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    loans = []

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        product = random.choice(LOAN_PRODUCTS)

        loan_amount = random.randint(5, 100) * 100000

        outstanding = round(
            loan_amount * random.uniform(0.8, 1.0),
            2
        )

        loans.append((
            generate_id("L"),
            customer_id,
            loan_date,
            product,
            loan_amount,
            outstanding,
            round(random.uniform(7.5, 14.5), 2),
            random.choice([36, 60, 84, 120, 180, 240]),
            "Active",
            0
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, loans)

    print(f"Added {count} daily loans.")


def create_daily_deposits(
    cursor,
    customer_ids,
    count,
    deposit_date
):

    sql = """
        INSERT INTO FactDeposit
        (
            DepositID,
            CustomerID,
            DepositDate,
            Product,
            Balance,
            InterestRate,
            MaturityDate,
            Status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    deposits = []

    for _ in range(count):

        customer_id = random.choice(customer_ids)

        product = random.choice(DEPOSIT_PRODUCTS)

        balance = random.randint(5, 150) * 10000

        if product == "Savings Account":
            rate = round(random.uniform(2.5, 4.0), 2)
            maturity = None

        elif product == "Current Account":
            rate = 0
            maturity = None

        elif product == "Fixed Deposit":
            rate = round(random.uniform(6.0, 7.5), 2)
            maturity = deposit_date + timedelta(
                days=random.choice([180, 365, 730])
            )

        else:
            rate = round(random.uniform(5.5, 7.0), 2)
            maturity = deposit_date + timedelta(days=365)

        deposits.append((
            generate_id("D"),
            customer_id,
            deposit_date,
            product,
            balance,
            rate,
            maturity,
            "Active"
        ))

    cursor.fast_executemany = True
    cursor.executemany(sql, deposits)

    print(f"Added {count} daily deposits.")


# ============================================================
# INITIAL DATASET
# ============================================================

def generate_initial_data():

    print()
    print("========================================")
    print(" Banking Copilot - Initial Data")
    print("========================================")
    print()

    conn = connect()
    cursor = conn.cursor()

    try:

        create_branches(cursor)

        customer_ids = create_customers(
            cursor,
            count=10000
        )

        create_loans(
            cursor,
            customer_ids,
            count=15000
        )

        create_deposits(
            cursor,
            customer_ids,
            count=10000
        )

        create_transactions(
            cursor,
            customer_ids,
            count=100000
        )

        conn.commit()

        print()
        print("========================================")
        print(" Initial data generation completed!")
        print("========================================")

    except Exception as e:

        conn.rollback()

        print()
        print("ERROR:")
        print(e)

    finally:

        cursor.close()
        conn.close()


# ============================================================
# MAIN
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Banking Copilot Data Generator"
    )

    parser.add_argument(
        "--initial",
        action="store_true",
        help="Generate initial banking dataset"
    )

    parser.add_argument(
        "--daily",
        action="store_true",
        help="Generate daily incremental data"
    )

    args = parser.parse_args()

    if args.initial:

        generate_initial_data()

    elif args.daily:

        conn = connect()
        cursor = conn.cursor()

        try:

            generate_daily_data(cursor)

            conn.commit()

        except Exception as e:

            conn.rollback()

            print()
            print("ERROR:")
            print(e)

        finally:

            cursor.close()
            conn.close()

    else:

        print("Please specify --initial or --daily")


if __name__ == "__main__":
    main()