import logging

def cleandata(rows):
    clean_rows= []
    for row in rows:
        try:
        
            branch= row["branch"].strip().title()
            product = row["product"].strip().title()
            qty=int(row["qty"])
            price =float(row["price"])
            currency = row["currency"].strip().upper()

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



#def display(clean_rows):
    for row in clean_rows:
        print("Branch:",row["branch"])
        print("product:",row["product"])
        print(f"Quantity:{row["qty"]}")
        print(f"Price:{row["price"]}")
        print()



def calculate_statistics(clean_rows):

    total_revenue = 0
    branch_totals = {}
    product_totals = {}

    api = API_data("https://open.er-api.com/v6/latest/EGP")
    data = api.load()
    rates = data["rates"]


    for row in clean_rows:

        branch = row["branch"]
        product = row["product"]
        qty = int(row["qty"])
        price = float(row["price"])
        currency = row["currency"]


        if currency == "EGP":
            price_egp = price
        else:
            price_egp = price / rates[currency]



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


report = calculate_statistics(clean_rows)


def save(report):

    with open("Outputs/report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


report = calculate_statistics(clean_rows)
save(report)
