import csv
import math


def print_table(headers, rows):
    """Print rows in a simple text table."""
    column_widths = [
        max(len(header), *(len(str(row[index])) for row in rows))
        if rows
        else len(header)
        for index, header in enumerate(headers)
    ]

    def format_row(row):
        return " | ".join(
            str(value).ljust(column_widths[index])
            for index, value in enumerate(row)
        )

    print(format_row(headers))
    print("-+-".join("-" * width for width in column_widths))
    for row in rows:
        print(format_row(row))


def parse_number(value, field_name):
    """Convert a CSV value to a finite number or explain why it is invalid."""
    cleaned_value = value.strip()
    if not cleaned_value:
        raise ValueError("blank " + field_name)

    number = float(cleaned_value)
    if not math.isfinite(number):
        raise ValueError("invalid " + field_name)
    return number


def find_products_to_reorder(filename):
    """Return products below their threshold and rows with invalid values."""
    required_columns = {
        "product_id",
        "category",
        "stock_level",
        "reorder_threshold",
    }
    products_to_reorder = []
    invalid_rows = []

    with open(filename, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError("CSV is missing required columns: " + missing)

        for row_number, row in enumerate(reader, start=2):
            product_id = (row.get("product_id") or "").strip()
            category = (row.get("category") or "").strip()
            raw_stock = (row.get("stock_level") or "").strip()
            raw_threshold = (row.get("reorder_threshold") or "").strip()
            row_issues = []

            if raw_stock.casefold() == "out of stock":
                stock_level = 0
            else:
                try:
                    stock_level = parse_number(raw_stock, "stock_level")
                except ValueError as error:
                    stock_level = None
                    row_issues.append(str(error))

            try:
                reorder_threshold = parse_number(
                    raw_threshold, "reorder_threshold"
                )
            except ValueError as error:
                reorder_threshold = None
                row_issues.append(str(error))

            if row_issues:
                invalid_rows.append(
                    (
                        row_number,
                        product_id,
                        category,
                        raw_stock or "(blank)",
                        "; ".join(row_issues),
                    )
                )
            elif stock_level < reorder_threshold:
                products_to_reorder.append((product_id, category))

    return products_to_reorder, invalid_rows


def main():
    """Read the inventory file and display the reorder report."""
    try:
        products, invalid_rows = find_products_to_reorder(
            "inventory_data.csv"
        )
    except FileNotFoundError:
        print("Error: inventory_data.csv was not found.")
        return
    except OSError as error:
        print("Error reading inventory_data.csv: " + str(error))
        return
    except ValueError as error:
        print("Error in inventory_data.csv: " + str(error))
        return

    print("Products requiring reordering:")
    if products:
        print_table(("Product ID", "Category"), products)
    else:
        print("No products require reordering.")
    print("Total products requiring reordering: " + str(len(products)))

    if invalid_rows:
        print("\nRows with blank or invalid inventory values:")
        print_table(
            ("Row", "Product ID", "Category", "Stock Level", "Issue"),
            invalid_rows,
        )


if __name__ == "__main__":
    main()
