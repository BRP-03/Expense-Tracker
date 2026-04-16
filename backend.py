import database as database
from dateutil import parser
from datetime import datetime
class add_expense():
    db=database.database_file()
    def get_categories(self):
        categories=["Select"]
        for tup in self.db.get_category():
            categories.append(tup[1].capitalize())
        return categories
    def insert_expense(self,date,note,category,amount):
        try:
            dt=parser.parse(date,dayfirst=True)
            clean_date=dt.strftime("%d %b %y")
        except ValueError:
            return "date"
        if not amount.isdigit():
            return "digit"
        if category=='Select':
            return 'category'
        self.db.add_expense(clean_date,note,category,amount)

class view_expense():
    db=database.database_file()
    categories=[]
    def search_exp(self,src):
        for i in self.db.get_category():
            self.categories.append(i[1])
        try:
            datetime.strptime(src,"%d %b %y")
            data=self.db.get_search_expenses(src,"date")
        except:
            if src.lower() in self.categories:
                data=self.db.get_search_expenses(src.lower(),"category")
            else :
                data=self.db.get_search_expenses(src.lower(),"note")
        return data
    
    def update_exp(self,id_x,date,note,category,amt):
        if float(amt) and category !='Select':
            try:
                datetime.strptime(date,"%d %b %y")
                self.db.update_expense(id_x,date,note.lower(),category.lower(),amt)
            except:
                return False
            return True
    
    def get_categories(self):
        categories=["Select"]
        for tup in self.db.get_category():
            categories.append(tup[1])
        return categories
    
    def get_date_between(self,start,end):
        date_format="%d %b %y"
        try:
            start_dt=datetime.strptime(start,date_format)
            end_dt=datetime.strptime(end,date_format)
            all_data=self.db.get_all_expense()
            filtered_data=[]
            for dt in all_data:
                try:
                    current_row_date=datetime.strptime(dt[1],date_format)
                    if start_dt<=current_row_date<=end_dt:
                        filtered_data.append(dt)
                except:
                    pass
        except:
            return False
        return filtered_data

class report():
    db=database.database_file()
    def get_month_data_class(self,month,val):
        selected_month=f"%{month} {datetime.now().strftime('%y')}"
        if val==1:
            data=self.db.get_month_data(selected_month)
        elif val==2:
            data=self.db.get_top_expenses(selected_month)
        return data
    
class dashboard_backend():
    def __init__(self):
        self.db=database.database_file()
    def get_total(self):
        val=self.db.get_total_expense()
        if not val[0]:
            return "Not available"
        else:
            return val
    def current_month_total(self):
        val=self.db.current_month_total_expense()
        if not val[0]:
            return "Not Available"
        else:
            return val
    
obj=dashboard_backend()
