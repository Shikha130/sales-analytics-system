# ===== IMPORTS =====
from utils.file_handler import read_sales_data

from utils.data_processor import (
    parse_transactions,
    validate_and_filter,
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,
    daily_sales_trend,
    find_peak_sales_day,
    low_performing_products,
    enrich_sales_data,
    save_enriched_data
)

from utils.api_handler import fetch_all_products, create_product_mapping
from utils.data_processor import generate_sales_report




def main():
   
    try:
        print("=" * 40)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 40)

        # [1/10] Read data
        print("\n[1/10] Reading sales data...")
        raw_data = read_sales_data("data/sales_data.txt")
        print(f"✓ Successfully read {len(raw_data)} transactions")

        # [2/10] Parse data
        print("\n[2/10] Parsing and cleaning data...")
        parsed_data = parse_transactions(raw_data)
        print(f"✓ Parsed {len(parsed_data)} records")

        # [3/10] Filter options
        regions = sorted(set(t["Region"] for t in parsed_data))
        amounts = [t["UnitPrice"] * t["Quantity"] for t in parsed_data]

        print("\n[3/10] Filter Options Available:")
        print("Regions:", ", ".join(regions))
        print(f"Amount Range: ₹{min(amounts)} - ₹{max(amounts)}")

        choice = input("\nDo you want to filter data? (y/n): ").lower()

        if choice == "y":
            region = input("Enter region (or press Enter to skip): ").strip() or None
            min_amt = input("Enter min amount (or press Enter): ").strip()
            max_amt = input("Enter max amount (or press Enter): ").strip()

            min_amt = float(min_amt) if min_amt else None
            max_amt = float(max_amt) if max_amt else None

            filtered_data, invalid_count, _ = validate_and_filter(
                parsed_data,
                region=region,
                min_amount=min_amt,
                max_amount=max_amt
            )
        else:
            filtered_data, invalid_count, _ = validate_and_filter(parsed_data)

        # [4/10] Validation summary
        print("\n[4/10] Validating transactions...")
        print(f"✓ Valid: {len(filtered_data)} | Invalid: {invalid_count}")

        # [5/10] Analysis
        print("\n[5/10] Analyzing sales data...")
        customer_analysis(filtered_data)
        daily_sales_trend(filtered_data)
        find_peak_sales_day(filtered_data)
        low_performing_products(filtered_data)
        print("✓ Analysis complete")

        # [6/10] Fetch products
        print("\n[6/10] Fetching product data from API...")
        products = fetch_all_products()
        print(f"✓ Fetched {len(products)} products")

        # [7/10]
        print("\n[7/10] Enriching sales data...")
        enriched_data = enrich_sales_data(filtered_data, products)

        success = sum(1 for t in enriched_data if t.get("API_Match"))
        print(f"✓ Enriched {success}/{len(enriched_data)} transactions")

                # [8/10] Saving enriched data
        print("\n[8/10] Saving enriched data...")
        save_enriched_data(enriched_data)
        print("✓ Saved to: data/enriched_sales_data.txt")

        # [9/10] Generating report
        print("\n[9/10] Generating report...")
        generate_sales_report(filtered_data, enriched_data)
        print("✓ Report saved to: output/sales_report.txt")

        # [10/10] Done
        print("\n[10/10] Process Complete!")
        print("=" * 40)

    except Exception as e:
        print("\n❌ ERROR OCCURRED")
        print(e)

if __name__ == "__main__":
    main()
