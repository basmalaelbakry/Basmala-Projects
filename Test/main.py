from DataTools.datasets import CSV_data, json_data, API_data
from DataTools.processing import cleandata, convert_currency, calculate_statistics, save_json, save_csv


def main():

    csv_rows = []
    json_rows = []
    rates = None
    clean_rows = []
    report = None

    while True:
        print("\n--- MENU ---")
        print("1. Load CSV Data")
        print("2. Load JSON Data")
        print("3. Load Currency Rates")
        print("4. Clean Data")
        print("5. Calculate Statistics")
        print("6. Save Report")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("See you soon!")
            break


        elif choice == "1":
            csv_dataset = CSV_data("data/sales.csv")
            csv_rows = csv_dataset.load()
            clean_rows = []
            report = None
            print("CSV data loaded successfully!")


        elif choice == "2":
            json_dataset = json_data("data/sales.json")
            json_rows = json_dataset.load()
            clean_rows = []
            report = None
            print("JSON data loaded successfully!")


        elif choice == "3":
            api = API_data("https://open.er-api.com/v6/latest/EGP")
            api_data = api.load()
            rates = api_data["rates"]
            print("Currency rates loaded successfully!")


        elif choice == "4":

            if not csv_rows and not json_rows:
                print("Please load CSV or JSON data first!")

            else:
                all_rows = csv_rows + json_rows
                clean_rows = cleandata(all_rows)

                if rates is not None:
                    clean_rows = convert_currency(clean_rows, rates)

                print("Data cleaned successfully!")


        elif choice == "5":
            if not clean_rows:
                print("Please load and clean data first!")

            else:
                report = calculate_statistics(clean_rows)
                print("Statistics calculated successfully!")
                print(report)


        elif choice == "6":
            if report is None:
                print("Please calculate statistics first!")

            else:
                save_json(report)
                save_csv(report)
                print("Reports saved successfully!")


        else:
            print("Invalid choice. Please try again.")




