class Admin:
    
     # ---------------- LOGIN ---------------- 
     
     
    def login(self):
        print("========== 👨‍💼ADMIN LOGIN ==========")
        userid = "Admin"
        password = "1234"
        
        attempts = 3
        
        while attempts > 0:
            
            user = input("Enter Username : ")
            passd = input("Enter Password :")
            
            if (user == userid and passd == password):
                print("\n🔐Login Successful...!")
                return True
            
            else:
               attempts -= 1
             
               if (user != userid and passd != password):
                    print("❌Invalid Username and Invalid Password!") 
                        
               elif user != userid:
                    print("❌Invalid Username!")   
                    
               elif passd != password:
                    print("❌Invalid Password!")
                
               print(f"Attempts Left :{attempts}")   
        print("Too many failed attempts. Returing to main meun..!")
        return False  
    
              
    def admin_menu(self):   
         
                ch = '0'
                while(ch != "9"):
                    print("""
                            ========== 👨‍💼ADMIN MENU ==========
                            1️⃣ ➕ Add Mobile
                            2️⃣ ❌ Delete Mobile
                            3️⃣ ✏️ Update Mobile
                            4️⃣ 📋 View All Mobiles
                            5️⃣ 👨‍💼 Add Seller
                            6️⃣ 👥 View Sellers
                            7️⃣ 🔍 Search Mobile
                            8️⃣  🔍 Search Seller
                            9️⃣ 🔓 Logout
                            """)
                    ch = input("Enter Choice:")
                    
                    if ch == '1':
                        self.add_mobile()
                    
                    elif ch == '2':
                        self.delete_mobile()
                    
                    elif ch == '3':
                        self.update_mobile()
                    
                    elif ch == '4':
                        self.view_mobile()
                    
                    elif ch == '5':
                        self.add_seller()
                    
                    elif ch == '6':
                        self.view_seller()
                        
                    elif ch == '7':
                        self.search_mobile()  
                    
                    elif ch == '8':
                        self.search_seller()      
                    
                    elif ch == '9':
                        print("🔓Admin Logged Out Successfully!")
                    
                    else:
                        print("❌Invalid Choice!")   
    
 # ---------------- ADD MOBILE ----------------                    
    def add_mobile(self):
        
        print("\n========== ADD MOBILE ==========")
        
        mobile_id = input("Enter Moblie ID:")
        name = input("Enter Mobile Name:").replace(" ", "_")    
        brand = input("Enter Brand:")    
        price = input("Enter Price:")    
        quantity = input("Enter Quntity:")    
        gift = input("Enter Free Gift:").replace(" ", "_")
        warranty = input("Enter Warranty:").replace(" ", "_")
        
        fp = open("Project/Mobile_Shop_Management_System/mobile.txt","a")
        
        # Write header only if file is empty
        if fp.tell() == 0:
            fp.write(f"{'ID':<10}{'NAME':<20}{'BRAND':<15}{'PRICE':<12}{'QUANTITY':<10}{'GIFT':<20}{'WARRANTY':<15}\n")
            fp.write("-" * 200 + "\n")
            
        fp.write(
            f"{mobile_id:<10}"
            f"{name:<20}"
            f"{brand:<15}"
            f"{price:<12}"
            f"{quantity:<10}"
            f"{gift:<20}"
            f"{warranty}\n"
        )
        fp.close()
        print("\nMobile Added Successfully!")  
            
 # ---------------- DELETE MOBILE -------------        
    def delete_mobile(self):
        print("\n========== 🗑️DELETE MOBILE ==========")
        
        mobile_id = input("Enter Mobile ID to Delete:")
        
        fp = open("Project/Mobile_Shop_Management_System/mobile.txt",'r')
        records = fp.readlines()
        fp.close()
        
        fp = open("Project/Mobile_Shop_Management_System/mobile.txt",'w')
        found = False
        
        for line in records:
            if line.startswith("ID") or line.startswith("---"):
                fp.write(line)
                
            elif line.strip().startswith(mobile_id):
                found = True
                
            else:
                fp.write(line)
               
        
        fp.close()
        
        if found:
            print("✅Mobile Deleted Successfully!")
        else:
            print("❌Mobile ID Not Found!")                
        
          
 # ---------------- ✏️UPDATE MOBILE ---------------
    def update_mobile(self):
        print("\n========== UPDATE MOBILE ==========")
        mobile_id = input("Enter Mobile ID To update:")
        
        fp = open("Project/Mobile_Shop_Management_System/mobile.txt", "r")
        records = fp.readlines()
        fp.close()
        
        fp = open("Project/Mobile_Shop_Management_System/mobile.txt", "w")
        found = False
        
        # Keep the table header
        for line in records:
            if line.startswith("ID") or line.startswith("---"):
                fp.write(line)
        
        # Check if this is the mobile to update
            elif line.strip().startswith(mobile_id):
                found = True
                
                print("\nEnter New Details") 
                 
                mobile_id = input("Enter Mobile ID:")
                name = input("Enter Mobile Name: ").replace("_"," ")
                brand = input("Enter Brand: ")
                price = input("Enter Price: ")
                quantity = input("Enter Quantity: ")
                gift = input("Enter Free Gift:").replace("_"," ")
                warranty = input("Enter Warranty:").replace("_"," ")
                     
                
                fp.write(
                    f"{mobile_id:<10}"
                    f"{name:<20}"
                    f"{brand:<15}"
                    f"{price:<12}"
                    f"{quantity:<10}"
                    f"{gift:<20}"
                    f"{warranty}\n"
                )
                
            else: 
                fp.write(line) 
        fp.close()        
            
        if found:
            print("✅Mobile Updated Successfully!")
        else:
            print("❌Mobile ID Not Found!") 
                                 
 # ---------------- 📱VIEW MOBILE ----------------       
    def view_mobile(self):
       print("\n==========📱AVAILABLE MOBILES ==========")
       
       try:
           fp = open("Project/Mobile_Shop_Management_System/mobile.txt", "r")
           records = fp.readlines()         
           
           if len(records) == 0:
               print("❌No Mobile Records Found!")
               
           else:  
               for line in records:
                   print(line, end="")
           fp.close()   
           
       except FileNotFoundError:
           print("mobile.txt File Not Found!")           
         
# ---------------- ➕ADD SELLER -------------------     
    def add_seller(self):
        print("\n========== 👨‍💼ADD SELLER ==========")
        
        seller_id = input("Enter Seller ID:")
        name = input("Enter Seller Name:").replace("_"," ")
        mobile = input("Enter Mobile Number:")
        address = input("Enter Addrress:").replace("_"," ")
        
        fp = open("Project/Mobile_Shop_Management_System/seller.txt", "a")
        
        # Write header if the file is empty
        
        if fp.tell() == 0:
            fp.write(f"{'ID':<10}{'Name':<20}{'Mobile':<15}{'Address':<20}\n")
            fp.write("-" * 70 + "\n")
            
        fp.write(f"{seller_id:<10}{name:<20}{mobile:<15}{address:<20}\n") 
        fp.close()    
        
        print("\n✅Seller Added Successfully!")  
        
# ---------------- 🔍SERACH MOBILE ----------------

    def search_mobile(self):
        print("\n========== 🔍 SEARCH MOBILE ==========")
        
        mobile_id = input("Enter Mobile ID:")
        found = False
        
        try:
            
            with open("Project/Mobile_Shop_Management_System/mobile.txt","r") as fp:
                for line in fp:
                    if line.startswith("ID") or line.startswith("---"):
                        continue
                    
                    data = line.split()
                    
                    if len(data) > 0 and data[0] == mobile_id:
                        print("\n✅ Mobile Found\n")
                        print(f"{'ID':<10}{'NAME':<20}{'BRAND':<15}{'PRICE':<12}{'QUANTITY':<10}{'GIFT':<20}{'WARRANTY':<15}")
                        print("-" * 105)
                        
                        print(line)
                        
                        found = True
                        break
                
            if not found:
                print("\n❌ Mobile Not Found.")
                
        except FileNotFoundError:
            print("❌ mobile.txt File Not Found.")        
                    
                
                
# ---------------- 🔍SERACH SELLER ---------------- 

    def search_seller(self):
         print("\n========== 🔍 SEARCH SELLER ==========")
         
         seller_id = input("Enter Seller ID:")
         
         found = False
         
         try:
             with open("Project/Mobile_Shop_Management_System/seller.txt","r") as fp:
             
                for line in fp:
                    if line.startswith("ID") or line.startswith("---"):
                        continue
                    data = line.split()
                    
                    if len(data) > 0 and data[0] == seller_id:
                        print("\n✅ Seller Found\n")
                        print(line)

                        found = True
                        break
             if not found:
                print("\n❌ Seller Not Found.")    
         except FileNotFoundError: 
             print("❌ seller.txt File Not Found.")       
                    
               
                        
# ---------------- 👥VIEW SELLER ----------------
    def view_seller(self):
        def view_mobile(self):
            print("\n========== VIEW ALL SELLER ==========")
       
        try:
           fp = open("Project/Mobile_Shop_Management_System/seller.txt", "r")
           records = fp.readlines()         
           
           if len(records) == 0:
               print("❌No Mobile Records Found!")
               
           else:  
               for line in records:
                   print(line, end="")
           fp.close()   
           
        except FileNotFoundError:
           print("seller.txt File Not Found!")       