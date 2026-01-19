# pylint: disable=all
def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    """

    transactions = []

    for line in raw_lines:
        parts = line.split('|')

        # Skip rows with incorrect number of fields
        if len(parts) != 8:
            continue

        try:
            transaction_id = parts[0].strip()
            date = parts[1].strip()
            product_id = parts[2].strip()

            # Remove commas from ProductName
            product_name = parts[3].replace(',', '').strip()

            # Clean and convert Quantity
            quantity = int(parts[4].replace(',', '').strip())

            # Clean and convert UnitPrice
            unit_price = float(parts[5].replace(',', '').strip())

            customer_id = parts[6].strip()
            region = parts[7].strip()

            transaction = {
                'TransactionID': transaction_id,
                'Date': date,
                'ProductID': product_id,
                'ProductName': product_name,
                'Quantity': quantity,
                'UnitPrice': unit_price,
                'CustomerID': customer_id,
                'Region': region
            }

            transactions.append(transaction)

        except ValueError:
            # Skip rows with conversion issues
            continue

    return transactions

def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    """

    valid_transactions = []
    invalid_count = 0

    total_input = len(transactions)

    # Collect available regions and amount range
    regions = set()
    amounts = []

    for tx in transactions:
        try:
            # Validation rules
            if (
                tx['Quantity'] <= 0 or
                tx['UnitPrice'] <= 0 or
                not tx['TransactionID'].startswith('T') or
                not tx['ProductID'].startswith('P') or
                not tx['CustomerID'].startswith('C') or
                not tx['Region']
            ):
                invalid_count += 1
                continue

            amount = tx['Quantity'] * tx['UnitPrice']

            regions.add(tx['Region'])
            amounts.append(amount)

            valid_transactions.append(tx)

        except KeyError:
            invalid_count += 1

    # Display available options
    if regions:
        print("Available regions:", sorted(regions))
    if amounts:
        print("Transaction amount range:",
              min(amounts), "to", max(amounts))

    # Filtering
    filtered_by_region = 0
    filtered_by_amount = 0

    filtered_transactions = []

    for tx in valid_transactions:
        amount = tx['Quantity'] * tx['UnitPrice']

        # Region filter
        if region and tx['Region'] != region:
            filtered_by_region += 1
            continue

        # Amount filters
        if min_amount and amount < min_amount:
            filtered_by_amount += 1
            continue
        if max_amount and amount > max_amount:
            filtered_by_amount += 1
            continue

        filtered_transactions.append(tx)

    filter_summary = {
        'total_input': total_input,
        'invalid': invalid_count,
        'filtered_by_region': filtered_by_region,
        'filtered_by_amount': filtered_by_amount,
        'final_count': len(filtered_transactions)
    }

    return filtered_transactions, invalid_count, filter_summary

def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions
    """

    total_revenue = 0.0

    for tx in transactions:
        total_revenue += tx['Quantity'] * tx['UnitPrice']

    return total_revenue

def region_wise_sales(transactions):
    """
    Analyzes sales by region
    """

    region_data = {}
    total_sales = calculate_total_revenue(transactions)

    for tx in transactions:
        region = tx['Region']
        amount = tx['Quantity'] * tx['UnitPrice']

        if region not in region_data:
            region_data[region] = {
                'total_sales': 0.0,
                'transaction_count': 0
            }

        region_data[region]['total_sales'] += amount
        region_data[region]['transaction_count'] += 1

    for region in region_data:
        region_data[region]['percentage'] = round(
            (region_data[region]['total_sales'] / total_sales) * 100, 2
        )

    sorted_regions = dict(
        sorted(
            region_data.items(),
            key=lambda item: item[1]['total_sales'],
            reverse=True
        )
    )

    return sorted_regions

def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold

    Returns: list of tuples
    (ProductName, TotalQuantity, TotalRevenue)
    """

    product_data = {}

    # Step 1: Aggregate data by ProductName
    for tx in transactions:
        product = tx['ProductName']
        quantity = tx['Quantity']
        revenue = quantity * tx['UnitPrice']

        if product not in product_data:
            product_data[product] = {
                'total_quantity': 0,
                'total_revenue': 0.0
            }

        product_data[product]['total_quantity'] += quantity
        product_data[product]['total_revenue'] += revenue

    # Step 2: Convert dictionary to list of tuples
    product_list = []
    for product, data in product_data.items():
        product_list.append(
            (product, data['total_quantity'], data['total_revenue'])
        )

    # Step 3: Sort by total quantity (descending)
    product_list.sort(key=lambda x: x[1], reverse=True)

    # Step 4: Return top n products
    return product_list[:n]

def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns
    """

    customer_data = {}

    for tx in transactions:
        customer_id = tx['CustomerID']
        amount = tx['Quantity'] * tx['UnitPrice']
        product = tx['ProductName']

        if customer_id not in customer_data:
            customer_data[customer_id] = {
                'total_spent': 0.0,
                'purchase_count': 0,
                'products_bought': set()
            }

        customer_data[customer_id]['total_spent'] += amount
        customer_data[customer_id]['purchase_count'] += 1
        customer_data[customer_id]['products_bought'].add(product)

    # Calculate average order value
    for customer_id in customer_data:
        customer_data[customer_id]['avg_order_value'] = round(
            customer_data[customer_id]['total_spent'] /
            customer_data[customer_id]['purchase_count'], 2
        )

        # Convert set to list
        customer_data[customer_id]['products_bought'] = list(
            customer_data[customer_id]['products_bought']
        )

    # Sort customers by total_spent descending
    sorted_customers = dict(
        sorted(
            customer_data.items(),
            key=lambda item: item[1]['total_spent'],
            reverse=True
        )
    )

    return sorted_customers

def daily_sales_trend(transactions):
    """
    Analyzes sales trends by date
    """

    daily_data = {}

    for tx in transactions:
        date = tx['Date']
        revenue = tx['Quantity'] * tx['UnitPrice']
        customer = tx['CustomerID']

        if date not in daily_data:
            daily_data[date] = {
                'revenue': 0.0,
                'transaction_count': 0,
                'unique_customers': set()
            }

        daily_data[date]['revenue'] += revenue
        daily_data[date]['transaction_count'] += 1
        daily_data[date]['unique_customers'].add(customer)

    # Convert customer sets to counts
    for date in daily_data:
        daily_data[date]['unique_customers'] = len(
            daily_data[date]['unique_customers']
        )

    # Sort by date (chronological order)
    sorted_daily_data = dict(sorted(daily_data.items()))

    return sorted_daily_data

def find_peak_sales_day(transactions):
    """
    Identifies the date with highest revenue
    Returns: (date, revenue, transaction_count)
    """

    daily_totals = {}

    for tx in transactions:
        date = tx['Date']
        revenue = tx['Quantity'] * tx['UnitPrice']

        if date not in daily_totals:
            daily_totals[date] = {
                'revenue': 0.0,
                'transaction_count': 0
            }

        daily_totals[date]['revenue'] += revenue
        daily_totals[date]['transaction_count'] += 1

    peak_date = None
    peak_revenue = 0.0
    peak_transactions = 0

    for date, stats in daily_totals.items():
        if stats['revenue'] > peak_revenue:
            peak_revenue = stats['revenue']
            peak_transactions = stats['transaction_count']
            peak_date = date

    return (peak_date, peak_revenue, peak_transactions)

def low_performing_products(transactions, threshold=10):
    """
    Identifies products with low sales
    Returns list of tuples:
    (ProductName, TotalQuantity, TotalRevenue)
    """

    product_data = {}

    # Step 1: Aggregate quantity and revenue per product
    for tx in transactions:
        product = tx['ProductName']
        quantity = tx['Quantity']
        revenue = quantity * tx['UnitPrice']

        if product not in product_data:
            product_data[product] = {
                'total_quantity': 0,
                'total_revenue': 0.0
            }

        product_data[product]['total_quantity'] += quantity
        product_data[product]['total_revenue'] += revenue

    # Step 2: Filter products below threshold
    low_products = []
    for product, data in product_data.items():
        if data['total_quantity'] < threshold:
            low_products.append(
                (product, data['total_quantity'], data['total_revenue'])
            )

    # Step 3: Sort by total quantity (ascending)
    low_products.sort(key=lambda x: x[1])

    return low_products
def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product information
    """

    enriched_transactions = []

    for txn in transactions:
        enriched_txn = txn.copy()  # keep original fields

        try:
            # Extract numeric product ID (P101 -> 101)
            product_id_str = txn.get("ProductID", "")
            numeric_id = int(product_id_str.replace("P", ""))

            if numeric_id in product_mapping:
                api_product = product_mapping[numeric_id]

                enriched_txn["API_Category"] = api_product.get("category")
                enriched_txn["API_Brand"] = api_product.get("brand")
                enriched_txn["API_Rating"] = api_product.get("rating")
                enriched_txn["API_Match"] = True
            else:
                enriched_txn["API_Category"] = None
                enriched_txn["API_Brand"] = None
                enriched_txn["API_Rating"] = None
                enriched_txn["API_Match"] = False

        except Exception:
            enriched_txn["API_Category"] = None
            enriched_txn["API_Brand"] = None
            enriched_txn["API_Rating"] = None
            enriched_txn["API_Match"] = False

        enriched_transactions.append(enriched_txn)

    return enriched_transactions
def save_enriched_data(enriched_transactions, filename="data/enriched_sales_data.txt"):
    """
    Saves enriched transactions back to file
    """

    headers = [
        "TransactionID", "Date", "ProductID", "ProductName",
        "Quantity", "UnitPrice", "CustomerID", "Region",
        "API_Category", "API_Brand", "API_Rating", "API_Match"
    ]

    with open(filename, "w", encoding="utf-8") as file:
        file.write("|".join(headers) + "\n")

        for txn in enriched_transactions:
            row = []
            for h in headers:
                value = txn.get(h)
                if value is None:
                    value = ""
                row.append(str(value))

            file.write("|".join(row) + "\n")

    print(f"✅ Enriched data saved to {filename}")


from datetime import datetime

def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    with open(output_file, 'w', encoding='utf-8') as f:

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        f.write("=" * 44 + "\n")
        f.write("        SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {now}\n")
        f.write(f"     Records Processed: {len(transactions)}\n")
        f.write("=" * 44 + "\n\n")

        # ===== OVERALL SUMMARY =====
        total_revenue = calculate_total_revenue(transactions)
        total_transactions = len(transactions)
        avg_order_value = total_revenue / total_transactions if total_transactions else 0

        dates = [t['Date'] for t in transactions]
        date_range = f"{min(dates)} to {max(dates)}"

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 44 + "\n")
        f.write(f"Total Revenue:        ₹{total_revenue:,.2f}\n")
        f.write(f"Total Transactions:   {total_transactions}\n")
        f.write(f"Average Order Value:  ₹{avg_order_value:,.2f}\n")
        f.write(f"Date Range:           {date_range}\n\n")

        # ===== REGION-WISE PERFORMANCE =====
        region_stats = region_wise_sales(transactions)

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 44 + "\n")
        f.write(f"{'Region':<10}{'Sales':<15}{'% of Total':<12}{'Transactions'}\n")

        for region, data in region_stats.items():
            f.write(
                f"{region:<10}"
                f"₹{data['total_sales']:,.0f}     "
                f"{data['percentage']:.2f}%      "
                f"{data['transaction_count']}\n"
            )
        f.write("\n")

        # ===== TOP 5 PRODUCTS =====
        top_products = top_selling_products(transactions, n=5)

        f.write("TOP 5 PRODUCTS\n")
        f.write("-" * 44 + "\n")
        f.write(f"{'Rank':<6}{'Product':<20}{'Qty':<8}{'Revenue'}\n")

        for i, (name, qty, rev) in enumerate(top_products, start=1):
            f.write(f"{i:<6}{name:<20}{qty:<8}₹{rev:,.0f}\n")

        f.write("\n")

        # ===== API ENRICHMENT SUMMARY =====
        total = len(enriched_transactions)
        success = sum(1 for t in enriched_transactions if t['API_Match'])
        failed = [t['ProductName'] for t in enriched_transactions if not t['API_Match']]
        success_rate = (success / total * 100) if total else 0

        f.write("API ENRICHMENT SUMMARY\n")
        f.write("-" * 44 + "\n")
        f.write(f"Total Records: {total}\n")
        f.write(f"Successfully Enriched: {success}\n")
        f.write(f"Success Rate: {success_rate:.2f}%\n")

        if failed:
            f.write("Failed Products:\n")
            for p in set(failed):
                f.write(f" - {p}\n")
