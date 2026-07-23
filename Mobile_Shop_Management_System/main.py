from admin import Admin
from seller import Seller
from customer import Customer


class MobileShop:
    def __init__(self):
        self.admin = Admin()
        self.seller = Seller()
        self.customer = Customer()
        
       
    def main_menu(self):
        ch = '0'
        while(ch != "4"):
            print("___________📱MOBILE SHOP MANAGEMENT SYSTEM📱___________")
            print("_" * 50)
            print("1️⃣ 👨‍💼 Admin")
            print("2️⃣ 👨‍💼 Seller")
            print("3️⃣ 👤 Customer")
            print("4️⃣ 🚪 Exit")
            print("_" * 60)
            
        
            ch = (input("Enter the choice:"))

            if ch == '1':
                if self.admin.login():
                    self.admin.admin_menu()

            elif ch == '2':
                if self.seller.login():
                    self.seller.seller_menu()
                    
            elif ch == '3':
               if self.customer.login():
                   self.customer.customer_menu()

            elif ch == '4':
                print("\n🙏 Thank You For Visiting Our Mobile Shop!")
                print("Have a Great Day! 😊") 
                break

            else:
                print("Invalid Choice! Try Again.")

# -------------------- MAIN --------------------
if __name__ == "__main__":
    shop = MobileShop()
    shop.main_menu()

                