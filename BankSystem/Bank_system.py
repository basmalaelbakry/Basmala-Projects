from abc import ABC, abstractmethod
class Account(ABC):

    @abstractmethod
    def deposit(self, amount):
        pass

     
    @abstractmethod
    def withdraw(self, amount):
        pass


    @abstractmethod
    def display_info(self):
        pass


class BankAccount(Account):
    def __init__(self, account_number, owner_name, balance):

        if not self.validate_account_number(account_number):
            raise ValueError("Invalid account number!")

        
        self.account_number = account_number
        self.owner_name = owner_name
        self._balance = 0
        self.balance = balance

        BankAccount.total_accounts += 1



    def display_info(self):
        print("Account Number:", self.account_number)
        print("Owner Name:", self.owner_name)
        print("Balance:", self.balance)



    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("The balance is a numeric value.")

        if value < 0:
            raise ValueError("The balance cannot be negative.")


        self._balance = value


    def deposit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            print("Invalid deposit amount!")

            return
    
        self.balance +=amount
        print("Deposit successful!")
        print("New Balance:", self.balance, "EGP")



    def withdraw(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
                print("Invalid withdraw amount!")
                return


        if amount > self.balance:
                print("Insufficient balance!")
                
                return
            
        self.balance -=amount
        print("Withdrawal successful!")
        print("New Balance:", self.balance, "EGP")



    bank_name = "National Bank"
    total_accounts = 0

    @classmethod
    def get_total_accounts(cls):
        return cls.total_accounts

    @classmethod
    def change_bank_name(cls, new_name):
        if not isinstance(new_name, str):
            raise ValueError("Invalid bank name!")

        cls.bank_name = new_name.strip()


    @staticmethod
    def validate_account_number(account_number):
        return (
            isinstance(account_number, str)
            and len(account_number) == 10
            and account_number.isdigit()
        )




if __name__ == "__main__":


    account1 = BankAccount("1234567890", "Ahmed", 5000)
    account2 = BankAccount("2345678901", "Mona", 3000)
    account3 = BankAccount("3456789012", "Omar", 7500)


    account1.display_info()

    account1.deposit(1000)
    account1.deposit(-200)

    account1.withdraw(1500)
    account1.withdraw(10000)

    print("Current Balance:", account1.balance)


    try:
        account1.balance = -500
    except ValueError as e:
        print(e)


    try:
        invalid_account = BankAccount("4567890123", "Mona", -100)
    except ValueError as e:
        print(e)


    try:
        invalid_account = BankAccount("12345ABC", "Sara", 1000)
    except ValueError as e:
        print(e)


    BankAccount.change_bank_name("Cairo Bank")
    print("Bank Name:", BankAccount.bank_name)
    print("Total Accounts:", BankAccount.get_total_accounts())


    try:
        account = Account()
    except TypeError as e:
        print(e)







