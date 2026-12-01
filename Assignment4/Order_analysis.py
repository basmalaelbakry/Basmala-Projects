
orders = [
    {
        "id": 101,
        "customer": "Ahmed",
        "city": "Alexandria",
        "items": [
            {"name": "Keyboard", "quantity": 1, "price": 700},
            {"name": "Mouse", "quantity": 2, "price": 250}
        ]
    },
    {
        "id": 102,
        "customer": "Sara",
        "city": "Cairo",
        "items": [
            {"name": "Headphones", "quantity": 1, "price": 900}
        ]
    },
    {
        "id": 103,
        "customer": "Ahmed",
        "city": "Alexandria",
        "items": [
            {"name": "USB Cable", "quantity": 3, "price": 100}
        ]
    },
    {
        "id": 104,
        "customer": "Omar",
        "city": "Giza",
        "items": [
            {"name": "Mouse", "quantity": 1, "price": 250},
            {"name": "Monitor", "quantity": 1, "price": 3500}
        ]
    },
    {
        "id": 105,
        "customer": "Mona",
        "city": "Cairo",
        "items": [
            {"name": "Keyboard", "quantity": 1, "price": 700},
            {"name": "USB Cable", "quantity": 2, "price": 100}
        ]
    }
]


customers = set()
cities = set()
products = set()

for order in orders:
    customers.add(order["customer"])
    cities.add(order["city"])

    for item in order["items"]:
        products.add(item["name"])

print("Unique Customers:", customers)
print("Number of Customers:", len(customers))

print("Unique Cities:", cities)
print("Number of Cities:", len(cities))

print("Unique Products:", products)
print("Number of Products:", len(products))



order_summary = []

for order in orders:
    order_summary.append(
        (order["id"], order["customer"], order["city"])
    )

for order_id, customer, city in order_summary:
    print(order_id, "-", customer, "-", city)



order_prices = {}

for order in orders:
    total_price = 0

    for item in order["items"]:
        total_price = total_price + (
            item["quantity"] * item["price"]
        )

    order_prices[order["id"]] = total_price

print("Order Prices:", order_prices)

total_revenue = sum(order_prices.values())

print("Total Revenue:", total_revenue, "EGP")



customer_spending = {}

for order in orders:
    customer = order["customer"]
    order_id = order["id"]

    if customer in customer_spending:
        customer_spending[customer] = (
            customer_spending[customer] + order_prices[order_id]
        )
    else:
        customer_spending[customer] = order_prices[order_id]

for customer, spending in customer_spending.items():
    print(customer, ":", spending, "EGP")




expensive_orders = []

for order_id, price in order_prices.items():
    if price > 1000:
        expensive_orders.append(order_id)

print("Expensive Orders:", expensive_orders)


cairo_orders = []

for order in orders:
    if order["city"] == "Cairo":
        cairo_orders.append(order["id"])

print("Cairo Orders:", cairo_orders)


high_spending_customers = {}

for customer, spending in customer_spending.items():
    if spending > 1000:
        high_spending_customers[customer] = spending

print("High Spending Customers:", high_spending_customers)




spending_values = list(customer_spending.values())
spending_values.sort(reverse=True)

sorted_customers = []

for spending in spending_values:
    for customer in customer_spending:
        if customer_spending[customer] == spending:

            found = False

            for name, amount in sorted_customers:
                if name == customer:
                    found = True

            if found == False:
                sorted_customers.append((customer, spending))


print("========== CUSTOMER RANKING ==========")
print("Rank Customer Total Spending")
print("--------------------------------------")

for rank, (customer, spending) in enumerate(sorted_customers, 1):
    print(rank, customer, spending, "EGP")
    