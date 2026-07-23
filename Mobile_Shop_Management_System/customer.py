from datetime import datetime

class Customer:
     # ---------------- LOGIN ----------------
    def login(self):
        print(" ========== 👤CUSTOMER LOGIN ========")
        userid = "Customer"
        password = "1234"
        
        attempts = 3
        
        while attempts > 0:
            
            user = input("👤Enter Username:")
            passd = input("🔑Enter Password:")
            
            if user == userid and passd == password:
                print("\n🔐Login Successfully...")
                return True
            
            else:
                attempts -= 1
                
                if user != userid and passd != password:
                    print("❌Invalid Username & Password. ")
                    
                elif user != userid:
                    print("❌Invalid Username.")
                    
                elif passd != password:
                    print("❌Invalid Password.")
                
                print(f"Attempts Left: {attempts}")
                
        print("\nToo many failed attempts. Returning to Main Meun...") 
        return False
    
    
 # ---------------- CUSTOMER MENU ----------------
 
    def customer_menu(self):
     
        ch = "0"
        while ch != '6':
                print("\n========== 👤CUSTOMER MENU ==========")
                print("1️⃣  📱 View Available Mobiles")
                print("2️⃣  🛍️ Buy Mobile")
                print("3️⃣  🛡️ View Warranty")
                print("4️⃣  🎁 View Free Gift")
                print("5️⃣  📝 View Purchase History")
                print("6️⃣  🔓 Logout")  
            
                ch = input("Enter Choice:")
                
                if ch == '1':
                    self.view_mobile()
                
                elif ch == '2':
                    self.buy_mobile()
                
                elif ch == '3':
                    self.view_warranty()
                    
                elif ch == '4':
                    self.view_gift()
                    
                elif ch == '5':
                    self.purchase_history()    
                    
                elif ch == '6':
                    print("🔓Customer Logout Successfully.")
                    break
                        
                else:
                    print("❌Invalid Choice!")
 # ---------------- METHODS ----------------
 
 # ---------------- VIEW MOBILES----------------  
    def view_mobile(self):
        print("\n========== AVAILABLE MOBILES ==========\n")
        
        try:
            fp = open("Project/Mobile_Shop_Management_System/mobile.txt","r")
            print(fp.read()) 
            fp.close()
        except FileNotFoundError:
            print("No Mobile Found.")
            
                                    
 # ---------------- BUY MOBILES-----------------  
    def buy_mobile(self):
        print("\n========== BUY MOBILE ==========")
        
        self.view_mobile()
        
        customer = input("Enter Customer Name :")
        mobile_no = (input("Enter Mobile No.:"))
        
        mobile_id = input("\nEnter Mobile ID:")
        
        
        found = False
        
        
        with open("Project/Mobile_Shop_Management_System/mobile.txt","r",encoding="utf-8") as fp:
            records =fp.readlines()
            
            new_records = []
            
            for line in records:
                if line.startswith("ID") or line.startswith("---"):
                    new_records.append(line)
                    continue
                
                data = line.split()
                
                #Skip invalid number
                if len(data) < 7:
                    continue    
            
                if data[0] == mobile_id:
                    found = True
                    
                    #Update stock
                    
                    name = data[1].replace("_", " ")
                    brand = data[2]
                    price = float(data[3])
                    stock = int(data[4])
                    gift = data[5].replace("_", " ")
                    warranty = data[6].replace("_", " ")
                    
                    print("\n✅ Mobile Found")
                    print("📱 Mobile Name :", name)
                    print("🏢 Brand       :", brand)
                    print("💰 Price       : ₹", price)
                    print("📦 Stock       :", stock)
                    print("🎁 Gift        :", gift)
                    print("🛡 Warranty    :", warranty)
        
                    quantity =int( input("\n Enter Quantity :"))
                    if stock == 0:
                        print(f"\n This Mobile is Out Of Stock.")
                        
                    if quantity > stock:
                        print(f"\n Only {stock} Mobile(s) Available.")
                        return
                    
                    total = price * quantity
                    
                    print("\n========== 🧾 PURCHASE DETAILS ==========")
                    print(f"👤 Customer      : {customer}")
                    print(f"📱 Mobile        : {name}")
                    print(f"🏢 Brand         : {brand}")
                    print(f"📱 Mobile No.    : {mobile_no}")
                    print(f"📦 Quantity      : {quantity}")
                    print(f"💰 Price         : ₹{price}")
                    print(f"💵 Total Amount  : ₹{total}")
                    print(f"🎁 Free Gift     : {gift}")
                    print(f"🛡 Warranty      : {warranty}")
                                        
                    
                    fp = open ("Project/Mobile_Shop_Management_System/sales.txt","a",encoding="utf-8") 
                    
                    if fp.tell() == 0:
                        fp.write(f"{'Customer':<15}{'Mobile No':<15}{'Mobile_ID':<12}{'Quantity':<10}{'Gift':<20}{'Warranty':<12}{'Date'}\n") 
                        fp.write("-" * 100 + "\n")
                        
                        # Always write the purchase
                    fp.write(f"{customer:<15}{mobile_no:<15}{mobile_id:<12}{quantity:<10}{gift:<20}{warranty:<12}{datetime.now().strftime('%d-%m-%Y')}\n")
                    
                    #reduce Stock
                    new_stock = stock - quantity
                    
                    new_line = f"{mobile_id:<10}{data[1]:<20}{brand:<15}{price:<12.0f}{new_stock:<10}{data[5]:<20}{data[6]}\n"
                    new_records.append(new_line)
                    
                        
                    print("\n✅ Purchase Successful") 
                    print(f"📦 Remaining Stock : {new_stock}")    
                    print("🙏 Thank You For Shopping With Us!")
                    
                    fp.close()
                else:
                    new_records.append(line)    
                
            if not found:
                    print("\n Mobile ID Not Found.")
                    return
            with open("Project/Mobile_Shop_Management_System/mobile.txt", "w", encoding="utf-8") as fp:
                fp.writelines(new_records)
                            
                                      
 # ---------------- VIEW WARRANTY---------------     
    def view_warranty(self):
        print("""
                🛡 WARRANTY DETAILS

                📱 Samsung   ➜ 2 Years
                📱 Apple     ➜ 1 Year
                📱 Vivo      ➜ 1 Year
                📱 Oppo      ➜ 1 Year
                📱 Redmi     ➜ 1 Year
                📱 OnePlus   ➜ 2 Years

                """) 
        
# ---------------- VIEW GIFTS------------------    
    def view_gift(self):
        print("""🎁 Available Gifts
            🎧 Headphones
            🔌 Charger
            📱 Mobile_Cover 
            ⌚ Smart_Watch
            🎉 Scratch_Card""")    
                        
                      
# ----------------VIEW PURCHASES HISTORY------------------    
    def purchase_history(self):
        print("\n========== PURCHASE HISTORY ==========\n")
        
        try : 
            fp = open("Project/Mobile_Shop_Management_System/sales.txt","r")
            print(fp.read())
            fp.close()
        except FileNotFoundError:
            print("No Purchases History")                                                                    
     
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
                           