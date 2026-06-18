from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        self.account_number = account_number
        self.owner_name = owner_name
        self._BaseAccount__balance = balance

    @property
    def balance(self):
        return self.__balance

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, name):
        self.__owner_name = " ".join(name.strip().upper().split())

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def _increase(self, amount):
        self.__balance += amount

    def _decrease(self, amount):
        self.__balance -= amount

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(acc_num):
        return acc_num.isdigit() and len(acc_num) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, balance, interest_rate):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._increase(amount)

    def withdraw(self, amount):
        fee = amount * 0.02

        if amount + fee > self.balance:
            raise ValueError("Không đủ tiền")

        self._decrease(amount + fee)

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._increase(interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, balance, credit_limit):
        super().__init__(account_number, owner_name, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._increase(amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi")

        self._decrease(amount)


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            return amount * 0.01
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        account.withdraw(amount)


def process_payment(gateway, account, amount):
    try:
        gateway.execute_pay(account, amount)
        print("Thanh toán thành công")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ")


accounts = []
current_account = None

while True:
    print("\n===== MENU =====")
    print("1. Mở tài khoản")
    print("2. Xem thông tin")
    print("3. Nạp/Rút")
    print("4. Tính lãi")
    print("5. Overloading")
    print("6. Thanh toán")
    print("7. Thoát")

    choice = input("Chọn: ")

    if choice == "1":
        acc_type = input("1.Saving 2.Credit 3.Hybrid: ")

        acc_num = input("Số tài khoản: ")

        if not BaseAccount.validate_account_number(acc_num):
            print("Số tài khoản không hợp lệ")
            continue

        owner = input("Tên chủ tài khoản: ")

        if acc_type == "1":
            rate = float(input("Lãi suất: "))
            current_account = SavingsAccount(acc_num, owner, 0, rate)

        elif acc_type == "2":
            limit = float(input("Hạn mức: "))
            current_account = CreditAccount(acc_num, owner, 0, limit)

        else:
            rate = float(input("Lãi suất: "))
            current_account = HybridAccount(acc_num, owner, 0, rate)

        accounts.append(current_account)
        print("Mở tài khoản thành công")

    elif choice == "2":
        if current_account:
            print("Loại:", current_account.__class__.__name__)
            print("Tên:", current_account.owner_name)
            print("Số dư:", f"{current_account.balance:,.0f}")
            print("MRO:", current_account.__class__.mro())
        else:
            print("Chưa có tài khoản")

    elif choice == "3":
        if not current_account:
            continue

        action = input("1.Nạp 2.Rút: ")
        amount = float(input("Số tiền: "))

        try:
            if action == "1":
                current_account.deposit(amount)

                if isinstance(current_account, HybridAccount):
                    cashback = current_account.cashback_reward(amount)

                    if cashback:
                        current_account.deposit(cashback)

                print("Nạp thành công")

            else:
                current_account.withdraw(amount)
                print("Rút thành công")

            print("Số dư:", f"{current_account.balance:,.0f}")

        except Exception as e:
            print(e)

    elif choice == "4":
        if isinstance(current_account, (SavingsAccount, HybridAccount)):
            interest = current_account.apply_interest()
            print("Tiền lãi:", f"{interest:,.0f}")
        else:
            print("Không hỗ trợ")

    elif choice == "5":
        if len(accounts) >= 2:
            other = accounts[0]

            if current_account < other:
                print("Nhỏ hơn")

            print("Tổng:", current_account + other)

    elif choice == "6":
        gateway = VNPayGateway()
        amount = float(input("Tiền hóa đơn: "))
        process_payment(gateway, current_account, amount)

    elif choice == "7":
        break
