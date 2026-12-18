import logging
import json
import csv


def cleandata(rows):

    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Sales must be a list of records")


    clean_rows= []
    for row in rows:
        try:
        
            branch= row["branch"].strip().title()
            product = row["product"].strip().title()
            qty=int(row["qty"])
            price =float(row["price"])
            currency = row.get("currency", "EGP").strip().upper()

            if qty <=0 or price <=0:
                raise ValueError("Quantity and price must be greater than zero")

            clean_rows.append({
                "branch":branch,
                "product":product,
                "qty":qty,
                "price":price,
                "currency": currency 
            })   
        

        except (ValueError, TypeError, KeyError)as error:
            logging.warning("Skipping sales record %s: %s", row, error)



    return clean_rows



def convert_currency(clean_rows, rates):

    converted_rows = []

    for row in clean_rows:

        currency = row["currency"]
        price = row["price"]

        if currency == "EGP":
            price_egp = price
        else:
            price_egp = price * rates[currency]

        converted_rows.append({
            "branch": row["branch"],
            "product": row["product"],
            "qty": row["qty"],
            "price": round(price_egp, 2),
            "currency": "EGP"
        })

    return converted_rows





def calculate_statistics(clean_rows):

    total_revenue = 0
    branch_totals = {}
    product_totals = {}


    for row in clean_rows:

        branch = row["branch"]
        product = row["product"]
        qty = int(row["qty"])
        price = float(row["price"])




        revenue = qty * price

        total_revenue += revenue


        branch_totals[branch] = branch_totals.get(branch, 0) + revenue


        product_totals[product] = product_totals.get(product, 0) + revenue


    average_sale = total_revenue / len(clean_rows)



    top_products = sorted(
        product_totals.items(),
        key=lambda item: item[1],
        reverse=True
    )[:3]






    return {
        "total_revenue": round(total_revenue, 2),
        "average_sale": round(average_sale, 2),
        "branch_totals": branch_totals,
        "product_totals": product_totals,
        "top_products": top_products
    }




def save_json(report):

    with open("Outputs/report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


def save_csv(report):

    with open("Outputs/report.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(["Branch", "Revenue"])

        for branch, revenue in report["branch_totals"].items():
            writer.writerow([branch, revenue])    