import sqlite3
import datetime
class database_file():
    def create_database(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("""
                        CREATE TABLE IF NOT EXISTS expenses(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    note TEXT,
                    category TEXT,
                    amount REAL
                    )
                """)
        cursor.execute("""
                    CREATE TABLE IF NOT EXISTS category(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category_name TEXT
                    )
            """)
        conn.commit()
        conn.close()

    def add_category(self,name):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("""
                        INSERT INTO category(category_name)
                    VALUES(?)
                """,(name.lower(),))
        conn.commit()
        conn.close()

    def get_category(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM category")
        data=cursor.fetchall()
        conn.close()
        return data

    def add_expense(self,date,note,category,amount):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("""
                    INSERT INTO expenses(date,note,category,amount)
                    VALUES(?,?,?,?)
            """,(date,note.lower(),category.lower(),amount))
        conn.commit()
        conn.close()

    def get_all_expense(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY id DESC")
        data=cursor.fetchall()
        conn.close()
        return data

    def update_expense(self,id,date,note,category,amount):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute(f"""
                    UPDATE expenses SET date=?,note=?,category=?,amount=? WHERE id=?
                """,(date,note.lower(),category.lower(),amount,id))
        conn.commit()
        conn.close()

    def delete_expense(self,id_x):
        conn=sqlite3.connect(r"data\expenses.db")
        curosr=conn.cursor()
        curosr.execute(f"DELETE FROM expenses WHERE id=?",(id_x,))
        conn.commit()
        conn.close()

    def get_total_expense(self,):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT SUM(amount) FROM expenses")
        tot_expense=cursor.fetchall()[0]
        conn.close()
        return tot_expense

    def get_category_totals(self,):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT category,SUM(amount) FROM expenses GROUP BY category")
        category_total=cursor.fetchall()
        conn.close()
        return category_total
    
    def delete_all_expenses(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("DELETE FROM expenses")
        conn.commit()
        conn.close()
    
    def delete_all_cartegories(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("DELETE FROM category")
        conn.commit()
        conn.close()

    def current_month_total_expense(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        current_month=f"%{datetime.datetime.now().strftime('%b %y')}"
        cursor.execute("SELECT SUM(AMOUNT) FROM expenses WHERE date LIKE ?",(current_month,))
        sum=cursor.fetchall()[0]
        conn.close()
        return sum
    
    def get_recent_expenses(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY id DESC LIMIT 10")
        data=cursor.fetchall()
        conn.close()
        return data
    
    def get_search_expenses(self,src,type):
        conn=sqlite3.connect(r"data\expenses.db")
        curosr=conn.cursor()
        if type=="date":
            curosr.execute("SELECT * FROM expenses WHERE date=?",(src,))
        elif type=="category":
            curosr.execute("SELECT * FROM expenses WHERE category=?",(src,))
        elif type=="note":
            curosr.execute("SELECT * FROM expenses WHERE note=?",(src,))
        data=curosr.fetchall()
        conn.close()
        return data
    
    def get_id_data(self,id):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM expenses WHERE id=?",(id,))
        data=cursor.fetchall()[0]
        conn.close()
        return data
    
    def get_data_between_amt_range(self,min_amt,max_amt):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM expenses WHERE amount BETWEEN ? AND ?",(min_amt,max_amt))
        data=cursor.fetchall()
        conn.close()
        return data
    
    def get_highest_category_total(slef):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor=conn.cursor()
        cursor.execute("SELECT category,SUM(amount) AS total FROM expenses GROUP BY category ORDER BY total DESC LIMIT 1")
        data=cursor.fetchall()[0]
        conn.close()
        return data
    
    def average_monthly_expense(self):
        conn = sqlite3.connect(r"data\expenses.db")
        cursor = conn.cursor()
        
        # %b format (Jan, Feb, Mar... Sep, Oct) use karein
        months = ['%Jan 26', '%Feb 26', '%Mar 26', '%Apr 26', '%May 26', '%Jun 26', 
                '%Jul 26', '%Aug 26', '%Sep 26', '%Oct 26', '%Nov 26', '%Dec 26']
        total_sum = 0
        months_with_data = 0      
        for month_pattern in months:
            cursor.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ?", (month_pattern,))
            result = cursor.fetchone()[0] # fetchone() use karna best hai yahan
            # Check karo ki result None toh nahi hai (Empty result ke liye)
            if result and result is not None:
                total_sum += float(result)
                months_with_data += 1 # Sirf un months ko count karo jinme kharcha hua hai
        conn.close()
        # Average nikalne ke liye
        if months_with_data > 0:
            avg = total_sum / months_with_data
            return round(avg, 2)
        return 0.0
    
    def get_month_data(self,selected_month):
        conn=sqlite3.connect(r"data\expenses.db")
        curosr=conn.cursor()
        curosr.execute("SELECT category , SUM(amount) FROM expenses WHERE date LIKE ? GROUP BY category",(selected_month,))
        data=curosr.fetchall()
        conn.close()
        return data
    
    def get_top_expenses(self,month):
        conn=sqlite3.connect(r"data\expenses.db")
        curosr=conn.cursor()
        curosr.execute("SELECT date,note,category,amount FROM expenses WHERE date LIKE ? ORDER BY amount DESC LIMIT 5",(month,))
        data=curosr.fetchall()
        conn.close()
        return data
    
    def get_all_month_total_exp(self):
        conn=sqlite3.connect(r"data\expenses.db")
        curosr=conn.cursor()
        months=["%Jan 26","%Feb 26","%Mar 26","%Apr 26","%May 26","%Jun 26","%Jul 26","%Aug 26","%Sep 26","%Oct 26","%Nov 26","%Dec 26"]
        months_data={}
        for i in months:
            curosr.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ?",(i,))
            months_data[i[1:4]]=curosr.fetchall()[0]
        conn.close()
        return months_data

    def get_daily_expenses_for_month(self, month_pattern):
        conn = sqlite3.connect(r"data\expenses.db")
        cursor = conn.cursor()
        query = "SELECT substr(date, 1, 2), SUM(amount) FROM expenses WHERE date LIKE ? GROUP BY 1 ORDER BY 1 ASC"
        cursor.execute(query, (month_pattern,))
        data = dict(cursor.fetchall())
        conn.close()
        return data # Returns: {'01': 500.0, '05': 200.0}
    
    def delete_category(self,name):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor = conn.cursor()
        cursor.execute("""DELETE FROM category WHERE category_name=?""",(name,))
        conn.commit()
        conn.close()

    def is_table_empty(self):
        conn=sqlite3.connect(r"data\expenses.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM expenses")
        check=cursor.fetchall()[0][0]
        conn.commit()
        conn.close()
        return check

obj=database_file()