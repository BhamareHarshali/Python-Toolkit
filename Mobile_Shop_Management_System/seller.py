class Seller:
    def login(self):
        print(" ========== 👨‍💼SELLER LOGIN ========")
        userid = "Seller"
        password = "1234"
        
        attempts = 3
        
        while attempts > 0:
            
            user = input("Enter Username:")
            passd = input("Enter Password:")
            
            if user == userid and passd == password :
                print("\n🔐Loing Successfully...")
                return True
            
            else:
                attempts -= 1
                
                if user != userid and passd != password :
                    print("❌Invalid Username & Password.")
                    
                elif user != userid:
                    print("❌Invalid Username.")
                    
                elif passd != password :
                    print("❌Invalid Password.")
                
                print(f"Attempts Left: {attempts}")
        print("\n❌Too many failed attempts. Returning to Main Menu...")
        return False    
    
                    
# ---------------- SELLER MENU ----------------
    def seller_menu(self):
        ch = "0"
        while ( ch != "7"):
            print("========== 👨‍💼SELLER MENU ==========")
            print("1️⃣  💰 Sell Mobile")
            print("2️⃣  ➕ Add Customer")
            print("3️⃣  📊 View Sales")
            print("4️⃣  👥 View Customers")
            print("5️⃣  🔍 Search Customer")
            print("6️⃣ 🧾 Generate Bill")
            print("7️⃣  🔓 Logout")
            
            ch = input("Enter Choice: ")
            
            if ch == "1":
                self.sell_mobile()
                
            elif ch == "2":
                self.add_customer()  
            
            elif ch == "3":
                self.view_sales()  
                
            elif ch == "4":
                self.view_customers()  
                
            elif ch == "5":
                self.search_customer()  
                
            elif ch == "6":
                self.genrate_bill()          
                
            elif ch == "7":
                print("🔓Seller Logout Successfully.")
                break
            else:
                print("❌Invalid Choice!")  
                
# ---------------- METHODS ----------------

    # ---------------- SELL MOBILE  ----------------
    def sell_mobile(self):
        print("\n💰 ========= SELL MOBILE =========")
        
        # Show available mobiles
        
        try:
            fp = open("Project/Mobile_Shop_Management_System/mobile.txt", "r")
            
            for line in fp:
                print(line, end="")
                
            fp.close()
            
        except FileNotFoundError:
            print("❌ Mobile file not found!")  
            return
        
        print()   
        
        mobile_id = input("Enter Mobile ID:")
        customer_name = input("Enter Customer Name:")
        quantity = input("Enter Quantity:")
        
        fp = open ("Project/Mobile_Shop_Management_System/sales.txt", "a") 
        
        # Header
        if fp.tell() == 0:
            fp.write(f"{'Mobile ID':<15}{'Customer':<20}{'Quantity':<10}\n")
            fp.write("-" * 100 + "\n")
            
        fp .write(f"{mobile_id:<15}{customer_name:<20}{quantity:<10}\n")
        
        fp.close()
        
        print("✅ Mobile Sold Successfully!")
            
    # ----------------ADD CUSTOMER ----------------
    def add_customer(self):
        print("\n👤 ========= ADD CUSTOMER =========")

        customer_id = input("Enter Customer ID:")
        name = input("Enter Customer Name:").replace("_"," ")
        mobile = input("Enter Mobile Number:")
        address = input("Enter Address:").replace("_"," ")
        
        fp = open("Project/Mobile_Shop_Management_System/customer.txt", "a")
        
        if fp.tell() == 0:
            fp.write(f"{'ID':<10}{'Name':<20}{'Mobile':<15}{'address':<20}\n")
            fp.write("-" * 70 + "\n")
            
        fp.write(f"{customer_id:<10}{name:<20}{mobile:<15}{address:<20}\n")
        fp.close()
        
        print("✅ Customer Added Successfully!") 
        
           
    # ----------------VIEW SALES ----------------    
    def view_sales(self):  
       print("\n========== 📊SALES ==========") 
       
       try:
           fp = open("Project/Mobile_Shop_Management_System/sales.txt", "r")
           print(fp.read())
           
           fp.close()
           
       except FileNotFoundError:
           print("❌ Sales File Not Found.")            
# ----------------VIEW CUSTOMER ----------------    
    def view_customers(self):
       print("\n========== 👥CUSTOMERS ==========")
       try:
           fp = open("Project/Mobile_Shop_Management_System/customer.txt", "r")
           print(fp.read())
           
           fp.close()
           
       except FileNotFoundError:
           print("❌ Customer File Not Found.")                
# ---------------- SEARCH CUSTOMER ----------------  

    def search_customer(self):
        print("\n========== 🔍 SEARCH CUSTOMER ==========")
        customer_id = input("Enter Customer ID : ")
        
        found = False
        
        try:
            fp = open("Project/Mobile_Shop_Management_System/customer.txt","r")
            
            for line in fp:
                
                if line.startswith("ID") or line.startswith("---"):
                    continue
                
                data = line.split()
                
                if data[0] == customer_id:
                    print("\n✅ Customer Found\n")
                    print(line)
                    
                    found = True
                    break
            fp.close()
             
            if found == False:
                print("\n❌ Customer Not Found.")      
                
        except FileNotFoundError:
            print("\n❌ customer.txt File Not Found.")
            
            
# -----------------  GENERATE BILL ------------------  
    def genrate_bill(self):
        print("\n========== 🧾 GENERATE BILL ==========") 
        
        customer= input("Customer Name : ").replace("_"," ")
        mobile = input("Mobile Name : ").replace("_"," ")
        mobile_no = int(input("Mobile No. :"))
        Price = float(input("Price : "))
        quantity = int (input("Quantity : ")) 
        
        total = Price * quantity
        
        print("\nChoose Payment Mode")
        print("1️⃣ Cash")
        print("2️⃣ Card")
        print("3️⃣ UPI")  
        
        ch = input("Enter Choice : ")
        
        if ch == "1":
            payment = "Cash"
            
        elif ch == "2":
            payment = "Card"
            
        else:
            payment = "UPI"     
            
        print("\n 🎁 Select Free Gift")
        print("1️⃣ 🎧 Headphones")
        print("2️⃣ 🔌 Charger")
        print("3️⃣ 📱 Mobile Cover")
        
        gift = input("Enter Choice : ")
        
        if gift == "1":
            gift = "Headphones"
            
        elif gift == "2":
            gift = "Charger"
            
        elif gift == "3":
            gift = "Mobile Cover"
            
        else:
            gift = "Smart Cover "
            
        warranty = "1 Year"
        
        print("\n================ BILL ================")

        print("👤 Customer :", customer)
        print("📱 Mobile   :", mobile)
        print("📞 Mobile No. :",mobile_no)
        print("📦 Quantity :", quantity)
        print("💰 Total    : ₹", total)
        print("💳 Payment  :", payment)
        print("🎁 Gift     :", gift)
        print("🛡 Warranty :", warranty)
        
        print("======================================")

        fp = open("Project/Mobile_Shop_Management_System/bill.txt","a",encoding="utf-8")
        fp.write("\n")
        fp.write("=" * 45 + "\n")
        fp.write("        📱 MOBILE SHOP BILL 📱\n")
        fp.write("=" * 45 + "\n")
        fp.write(f"👤Customer : {customer}\n")
        fp.write(f"📱Mobile : {mobile}\n")
        fp.write(f"📞Mobile No. :{mobile_no}\n")
        fp.write(f"📦Quantity : {quantity}\n")
        fp.write(f"💰Total    : {total}\n")
        fp.write(f"💳Payment  : {payment}\n")
        fp.write(f"🎁Gift     : {gift}\n")
        fp.write(f"🛡Warranty : {warranty}\n")
        
        fp.close()
        
        print("\n✅ Bill Saved Successfully.")        
                      
                                   
                    
                    