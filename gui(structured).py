import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import backend, database
from datetime import datetime
from tkinter import filedialog
import pandas as pd
import calendar
import mplcursors

# ==============================================================================
# GLOBAL STATE FLAGS
# Ye flags track karte hain ki kaunse frames ko next visit par refresh karna hai.
# Jab bhi koi expense add/update/delete hoti hai, to dashboard, report_frame,
# aur view_frame ke flags True ho jaate hain — taaki stale data na dikhe.
# ==============================================================================
global need_update, new_category_added
need_update = {"dashboard": False, "view_frame": False, "report_frame": False}
new_category_added = False


# ==============================================================================
# CLASS: dashboard
# ==============================================================================
class dashboard():
    """
    Dashboard screen — app khulne par sabse pehle dikhne wala screen.
    Yahan total expense, current month expense, recent activity table,
    aur category-wise pie chart dikhti hai.
    """

    # ------------------------------------------------------------------
    # PUBLIC METHODS
    # ------------------------------------------------------------------

    def __init__(self, parent_frame=None):
        """
        Dashboard ke saare UI widgets banata hai.
        Agar database empty hai to sirf ek error message dikhata hai.
        Warna left side par stats + recent activity table aur
        right side par pie chart render karta hai.
        """
        db = database.database_file()
        be = backend.dashboard_backend()

        # Database empty check
        if db.is_table_empty() == 0:
            ctk.CTkLabel(
                dashboard_frame,
                text="Database is empty. Please try to add some expenses....",
                fg_color='red',
                font=("Arial", 40, "bold")
            ).pack(anchor='center', pady=100)
            return

        # ---- Layout: Left frame (stats + recent table) ----
        left_frame_dashboard = ctk.CTkFrame(parent_frame, width=800, fg_color="transparent")
        left_frame_dashboard.pack(side='left', fill='y')

        # ---- Layout: Right frame (pie chart) ----
        right_frame_dashboard = ctk.CTkFrame(parent_frame, width=350, fg_color="transparent")
        right_frame_dashboard.pack(side='left', fill='y')
        right_frame_dashboard.pack_propagate(False)

        self._build_stats_cards(left_frame_dashboard, be)
        self._build_recent_activity(left_frame_dashboard, db)
        self._build_pie_chart(right_frame_dashboard, db)

    def refresh_data(self):
        """
        Dashboard frame ke saare widgets destroy karke __init__ dobara call karta hai.
        Ye tab call hota hai jab need_update["dashboard"] == True ho.
        """
        for widget in dashboard_frame.winfo_children():
            widget.destroy()
        need_update["dashboard"] = False
        self.__init__(dashboard_frame)

    # ------------------------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------------------------

    def _build_stats_cards(self, parent, be):
        """
        Top section mein do cards banata hai:
        - Total Expense (sabhi time ka)
        - This Month Expense (current month ka)
        """
        tot_bal_frame_p = ctk.CTkFrame(
            parent, fg_color="gray20", border_color='black',
            corner_radius=10, height=200
        )
        tot_bal_frame_p.pack(padx=20, pady=20)

        tot_bal_frame_c_1 = ctk.CTkFrame(
            tot_bal_frame_p, fg_color="gray30", corner_radius=10,
            border_color='gray40', border_width=2, height=200, width=385
        )
        tot_bal_frame_c_1.grid(row=0, column=0, padx=10, pady=15)
        tot_bal_frame_c_1.pack_propagate(False)

        tot_bal_frame_c_2 = ctk.CTkFrame(
            tot_bal_frame_p, fg_color="gray30", corner_radius=10,
            border_color='gray40', border_width=2, height=200, width=385
        )
        tot_bal_frame_c_2.grid(row=0, column=1, padx=10, pady=15)
        tot_bal_frame_c_2.pack_propagate(False)

        tot_font = ctk.CTkFont(family="Inter", size=30)
        amt_font = ctk.CTkFont(family="Inter", size=60, weight='bold')

        ctk.CTkLabel(tot_bal_frame_c_1, text="Total Expense", text_color="gray80", font=tot_font).pack(pady=(30, 20))
        ctk.CTkLabel(tot_bal_frame_c_1, text=be.get_total(), text_color="#2ECC71", font=amt_font).pack()

        ctk.CTkLabel(tot_bal_frame_c_2, text="This Month Expense", text_color="gray80", font=tot_font).pack(pady=(30, 20))
        ctk.CTkLabel(tot_bal_frame_c_2, text=be.current_month_total(), text_color="#2ECC71", font=amt_font).pack()

    def _build_recent_activity(self, parent, db):
        """
        Lower section mein last 10 expenses ki table banata hai.
        Columns: Date | Description | Category | Amount
        Alternating row colors use karta hai readability ke liye.
        """
        lower_frame = ctk.CTkFrame(parent, fg_color="gray20")
        lower_frame.pack(fill='x', padx=20, pady=(0, 20))

        ctk.CTkLabel(
            lower_frame, text="Recent Activity",
            font=("Inter", 20, 'bold'), anchor='w'
        ).pack(pady=(10, 0), padx=20, anchor='w')

        # Header row
        header_frame = ctk.CTkFrame(lower_frame, fg_color="#2b2e3b", height=30, corner_radius=10)
        header_frame.pack(fill='x', padx=20)
        header_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")

        headers = ["Date", "Description", "Category", "Amount"]
        for i, text in enumerate(headers):
            ctk.CTkLabel(
                header_frame, text=text,
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                text_color="#9da1aa"
            ).grid(row=0, column=i, pady=10, sticky="w", padx=20)

        # Scrollable data rows
        recent_frame = ctk.CTkScrollableFrame(lower_frame, fg_color="gray20", height=400, corner_radius=10)
        recent_frame.pack(fill='x', padx=10)
        recent_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")

        data = db.get_recent_expenses()
        for index, (id, date, desc, cat, amt) in enumerate(data):
            row_bg = "#21242d" if index % 2 == 0 else "transparent"
            row_frame = ctk.CTkFrame(recent_frame, fg_color=row_bg, corner_radius=5)
            row_frame.grid(row=index, column=0, columnspan=4, sticky="ew", pady=1)
            row_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")

            desc_label = ctk.CTkLabel(row_frame, text=desc, text_color="white", wraplength=100, justify="left")
            ctk.CTkLabel(row_frame, text=date, text_color="white").grid(row=0, column=0, padx=20, pady=10, sticky="w")
            desc_label.grid(row=0, column=1, padx=20, pady=10, sticky="w")
            ctk.CTkLabel(row_frame, text=cat, text_color="white").grid(row=0, column=2, padx=20, pady=10, sticky="w")
            ctk.CTkLabel(
                row_frame, text=amt, text_color="#e74c3c",
                font=ctk.CTkFont(weight="bold")
            ).grid(row=0, column=3, padx=20, pady=10, sticky="w")

    def _build_pie_chart(self, parent, db):
        """
        Right side par category-wise pie chart render karta hai matplotlib se.
        Chart mein legend bhi hoti hai jisme category name, amount aur % dikh ta hai.
        """
        chart_frame = ctk.CTkFrame(parent, height=600, fg_color='#333333', corner_radius=10)
        chart_frame.pack(padx=(0, 20), pady=20, fill='x')
        chart_frame.pack_propagate(False)

        plt.rcParams.update({'font.size': 11, 'text.color': 'white'})

        totals = {}
        data2 = db.get_category_totals()
        for row in data2:
            category = row[0].capitalize()
            amount = float(row[1])
            totals[category] = totals.get(category, 0) + amount

        total_val = sum(totals.values())
        sorted_data = sorted(totals.items(), key=lambda x: x, reverse=True)
        labels = [f"{x[0]}: ₹{int(x[1])} ({(x[1]/total_val)*100:.1f}%)" for x in sorted_data]
        values = [x[1] for x in sorted_data]

        fig, ax = plt.subplots(figsize=(4, 5), facecolor="#333333")
        ax.set_facecolor("#333333")
        colors_palette = plt.get_cmap('Dark2').colors
        plt.close('all')
        wedges, _ = ax.pie(values, startangle=140, radius=1.2, colors=colors_palette)
        ax.legend(
            wedges, labels, title="Categories",
            loc="upper center", bbox_to_anchor=(0.5, -0.1),
            facecolor="#2B2B2B", edgecolor="white",
            fontsize=9, labelcolor="white", frameon=True
        )
        current_m = datetime.now().strftime("%B")
        ax.set_title(f"Expense by\nCategory ({current_m})", color='white', fontsize=11, fontweight='bold', pad=20)
        fig.tight_layout()

        for widget in chart_frame.winfo_children():
            widget.destroy()

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=10)
        plt.close(fig)

    # ==========================================================================
    # CLASS FLOW SUMMARY — dashboard
    # ==========================================================================
    # 1. App start hone par change_color() se dashboard() ka __init__ call hota hai.
    # 2. __init__ pehle database empty check karta hai. Agar empty hai to sirf
    #    error message dikhata hai aur return kar deta hai.
    # 3. Agar data hai, to layout ke liye left aur right frame banata hai.
    # 4. _build_stats_cards() — be.get_total() aur be.current_month_total() se
    #    do summary cards top mein banata hai.
    # 5. _build_recent_activity() — db.get_recent_expenses() se last 10 entries
    #    ek scrollable table mein dikhata hai.
    # 6. _build_pie_chart() — db.get_category_totals() se category-wise totals
    #    lekar right side par matplotlib pie chart render karta hai.
    # 7. Jab bhi koi expense add/delete/update hoti hai, need_update["dashboard"]
    #    True set hota hai. Agli baar user dashboard par click kare to
    #    change_color() mein refresh_data() call hota hai jo sab kuch
    #    dobara rebuild karta hai.
    # ==========================================================================


# ==============================================================================
# CLASS: add_expenses_class
# ==============================================================================
class add_expenses_class():
    """
    "Add Expenses" screen — user yahan naya expense entry karta hai.
    Fields: Date, Description (note), Amount, Category (dropdown).
    Validation backend se hoti hai. Error popup dikhata hai agar input galat ho.
    """

    # ------------------------------------------------------------------
    # PUBLIC METHODS
    # ------------------------------------------------------------------

    def __init__(self):
        """
        Add expense form ke saare widgets banata hai.
        SAVE button press hone par calling_add_expense() call hota hai.
        """
        be = backend.add_expense()

        add_frame = ctk.CTkFrame(
            add_expenses, height=400, width=400, corner_radius=10,
            fg_color='gray20', border_color='gray60', border_width=2
        )
        add_frame.grid(row=0, column=0, padx=(370, 0), pady=(50, 0), sticky='w')
        add_frame.grid_propagate(False)

        categories = be.get_categories()

        # Date field
        ctk.CTkLabel(
            add_frame, text="Date", text_color='gray80',
            font=ctk.CTkFont(family="Inter", size=15, weight='bold')
        ).grid(row=0, column=0, sticky='w', padx=10, pady=(10, 2))
        date = ctk.CTkEntry(
            add_frame, width=380, corner_radius=8, border_color='gray80',
            height=30, border_width=1,
            font=ctk.CTkFont(family='Inter', size=15), placeholder_text="day/month/year"
        )
        date.grid(row=1, column=0, padx=10)

        # Description field
        ctk.CTkLabel(
            add_frame, text="Description", text_color='gray80',
            font=ctk.CTkFont(family="Inter", size=15, weight='bold')
        ).grid(row=2, column=0, sticky='w', padx=10, pady=5)
        note_ = ctk.CTkTextbox(
            add_frame, width=380, corner_radius=8, border_color='gray80',
            height=80, border_width=1, fg_color='transparent',
            font=ctk.CTkFont(family='Inter', size=15), wrap='word'
        )
        note_.grid(row=3, column=0, padx=10)

        # Amount field
        ctk.CTkLabel(
            add_frame, text="Amount", text_color='gray80',
            font=ctk.CTkFont(family="Inter", size=15, weight='bold')
        ).grid(row=4, column=0, sticky='w', padx=10, pady=5)
        amount = ctk.CTkEntry(
            add_frame, width=380, corner_radius=8, border_color='gray80',
            height=30, placeholder_text="00",
            border_width=1, font=ctk.CTkFont(family='Inter', size=15)
        )
        amount.grid(row=5, column=0, padx=10)

        # Category dropdown
        ctk.CTkLabel(
            add_frame, text="Category", text_color='gray80',
            font=ctk.CTkFont(family="Inter", size=15, weight='bold')
        ).grid(row=6, column=0, sticky='w', padx=10, pady=5)
        self.cate = ctk.CTkComboBox(
            add_frame, height=30, width=380,
            font=ctk.CTkFont(family="inter", size=20),
            border_width=1, values=categories, border_color='gray80'
        )
        self.cate.grid(row=7, column=0, sticky='w', padx=10)

        # Save button
        ctk.CTkButton(
            add_frame, text="SAVE EXPENSE", fg_color="#2ECC71",
            font=ctk.CTkFont(family="Inter", size=15),
            command=lambda: self._calling_add_expense(
                date, note_, amount, be
            )
        ).grid(row=8, column=0, padx=100, pady=30)

    def change_categories(self):
        """
        Settings mein naya category add hone ke baad dropdown refresh karta hai.
        change_color() se call hota hai jab new_category_added == True ho.
        """
        be = backend.add_expense()
        new_values = be.get_categories()
        self.cate.configure(values=new_values)

    # ------------------------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------------------------

    def _calling_add_expense(self, date, note_, amount, be):
        """
        SAVE button ka callback.
        backend.insert_expense() se validation karta hai.
        - Success: fields clear karta hai, need_update flags set karta hai.
        - Failure: error type ke hisaab se popup dikhata hai.
        """
        dt = date.get()
        note = note_.get("1.0", ctk.END).strip()
        amt = amount.get()
        category = self.cate.get()

        result = be.insert_expense(dt, note, category, amt)

        if result:
            # Error popup
            top = ctk.CTkToplevel()
            width, heigth = 200, 150
            screen_width = app.winfo_screenwidth()
            screen_height = app.winfo_screenheight()
            center_x = int((screen_width - width) / 2)
            center_y = int((screen_height - heigth) / 2)
            top.geometry(f"{width}x{heigth}+{center_x}+{center_y}")
            top.title("Error")
            top.transient(app)

            if result == "date":
                ctk.CTkLabel(
                    top, text="Please Enter Correct\n Date in Correct format",
                    font=ctk.CTkFont(family="Inter", size=15), text_color="red"
                ).pack(anchor='center', pady=10)
            elif result == "digit":
                ctk.CTkLabel(
                    top, text="Please Enter Correct \nAmount...",
                    font=ctk.CTkFont(family="Inter", size=15), text_color="red"
                ).pack(anchor='center', pady=10)
            elif result == "category":
                ctk.CTkLabel(
                    top, text="Please Select \nCategory",
                    font=ctk.CTkFont(family="Inter", size=15), text_color="red"
                ).pack(anchor='center', pady=10)

            ctk.CTkButton(
                top, text="Close", font=ctk.CTkFont(family='Inter', size=15),
                width=20, command=top.destroy
            ).pack(anchor='w', padx=5, pady=30)

        else:
            # Success: flags set karo aur fields clear karo
            need_update["dashboard"] = True
            need_update["report_frame"] = True
            need_update["view_frame"] = True
            date.delete(0, 'end')
            note_.delete("1.0", "end")
            amount.delete(0, 'end')
            self.cate.set("Select")

    # ==========================================================================
    # CLASS FLOW SUMMARY — add_expenses_class
    # ==========================================================================
    # 1. User "Add Expenses" sidebar button click kare to change_color() se
    #    add_expenses_class() ka __init__ ek baar call hota hai (lazy loading).
    # 2. __init__ ek form card banata hai jisme Date, Description, Amount,
    #    Category (ComboBox) aur SAVE button hote hain.
    # 3. User SAVE press kare to _calling_add_expense() call hota hai jo
    #    backend.add_expense().insert_expense() ko call karta hai.
    # 4. backend validation karta hai:
    #    - "date"     → date format galat hai
    #    - "digit"    → amount number nahi hai
    #    - "category" → "Select" selected hai (koi category nahi chuni)
    #    - None       → success
    # 5. Error hone par CTkToplevel popup dikhata hai relevant message ke saath.
    # 6. Success par form clear hoti hai aur dashboard/report/view ke
    #    need_update flags True set hote hain.
    # 7. Agar settings mein naya category add ho, to change_color() se
    #    change_categories() call hota hai jo ComboBox refresh karta hai.
    # ==========================================================================


# ==============================================================================
# CLASS: view_expenses_class
# ==============================================================================
class view_expenses_class():
    """
    "View Expenses" screen — saari expenses ki scrollable table dikhata hai.
    Features: Search, Filter (date range / amount range), Select row, Update, Delete, Load More.
    Right panel mein filter options dynamically render hote hain.
    """

    # ------------------------------------------------------------------
    # PUBLIC METHODS
    # ------------------------------------------------------------------

    def __init__(self):
        """
        View expenses screen ke saare frames aur widgets banata hai.
        Left side: search bar + action buttons + scrollable expense table.
        Right side: filter panel (date range / amount range).
        """
        db = database.database_file()
        be = backend.view_expense()

        if db.is_table_empty() == 0:
            ctk.CTkLabel(
                view_expenses,
                text="Database is empty. Please try to add some expenses....",
                fg_color='red', font=("Arial", 40, "bold")
            ).pack(anchor='center', pady=100)
            return

        # Instance state variables
        self.selected_row = None       # Currently selected row frame
        self.all_rows = {}             # {index: [select_btn, row_frame, id_x]}
        self.previous_selected = None  # Previous select button (to reset its text)
        self.id_x = None               # ID of currently selected expense
        self.min = 0                   # Pagination: start index
        self.max = 20                  # Pagination: end index
        self.load_frame = None         # "Load more" button frame

        # ---- Left Panel Layout ----
        self.left_frame = ctk.CTkFrame(view_expenses, fg_color="transparent", width=900)
        self.left_frame.pack(side='left', fill='y')
        self.left_frame.pack_propagate(False)

        self.top_frame_left = ctk.CTkFrame(self.left_frame, height=70, fg_color='transparent')
        self.top_frame_left.pack(fill='x')
        self.top_frame_left.grid_propagate(False)

        self.bottom_frame_left = ctk.CTkFrame(self.left_frame, fg_color='transparent')
        self.bottom_frame_left.pack(fill="both", expand=True)
        self.bottom_frame_left.pack_propagate(False)

        # Table header
        self.header_frame = ctk.CTkFrame(self.bottom_frame_left, fg_color="#2b2e3b", height=30, corner_radius=10)
        self.header_frame.pack(fill='x', padx=20)
        self.header_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="column")
        for col, text in enumerate(["Date", "Note", "Category", "Amount", ""]):
            ctk.CTkLabel(
                self.header_frame, text=text,
                font=ctk.CTkFont(family="Inter", size=14, weight="bold"),
                text_color="#9da1aa"
            ).grid(row=0, column=col, pady=10, sticky="w", padx=20)

        # Scrollable rows frame
        self.rows_frame = ctk.CTkScrollableFrame(
            self.bottom_frame_left, fg_color="gray20", height=450, corner_radius=10
        )
        self.rows_frame.pack(fill='x', padx=20)
        self.rows_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="column")

        # ---- Right Panel Layout ----
        self.right_frame = ctk.CTkFrame(
            view_expenses, fg_color="transparent", width=300,
            border_width=2, border_color='gray60', height=470
        )
        self.right_frame.pack(side='right', fill='both', padx=20, pady=(75, 15))

        self.top_frame_right = ctk.CTkFrame(self.right_frame, fg_color='transparent', height=120)
        self.top_frame_right.pack(fill='x', padx=5, pady=5)
        self.top_frame_right.grid_propagate(False)

        self.center_frame_right = ctk.CTkFrame(self.right_frame, fg_color="transparent", height=180)
        self.center_frame_right.pack(fill='x', padx=5, pady=5)
        self.center_frame_right.pack_propagate(False)

        self.bottom_frame_right = ctk.CTkFrame(self.right_frame, fg_color='transparent', height=60)
        self.bottom_frame_right.pack(fill='x', padx=5, pady=30)

        # ---- Search Bar ----
        search = ctk.CTkEntry(
            self.top_frame_left, width=300,
            font=ctk.CTkFont(family="Inter", size=15), border_color='gray60',
            placeholder_text='⌕ Search Date/Note/Category',
            placeholder_text_color='gray60', corner_radius=20
        )
        search.grid(row=0, column=0, pady=20, padx=(10, 3))

        # ---- Action Buttons ----
        ctk.CTkButton(
            self.top_frame_left, text="Search",
            font=ctk.CTkFont(family="Inter", size=15), width=20,
            fg_color='transparent', border_color='gray60', border_width=2, corner_radius=20,
            command=lambda: self._search_expense(search.get(), be)
        ).grid(row=0, column=1, pady=20, padx=2)

        ctk.CTkButton(
            self.top_frame_left, text='Update',
            font=ctk.CTkFont(family="Inter", size=15),
            fg_color='transparent', border_color='gray60', border_width=2, corner_radius=20, width=25,
            command=lambda: self._update_row(db, be)
        ).grid(row=0, column=2, pady=20, padx=(60, 4))

        ctk.CTkButton(
            self.top_frame_left, text='Delete',
            font=ctk.CTkFont(family="Inter", size=15),
            fg_color='transparent', border_color='gray60', border_width=2, corner_radius=20, width=25,
            command=lambda: self._delete_exp(db)
        ).grid(row=0, column=3, pady=20, padx=4)

        ctk.CTkButton(
            self.top_frame_left, text='Filter',
            font=ctk.CTkFont(family="Inter", size=15), width=25,
            fg_color='transparent', border_color='gray60', border_width=2, corner_radius=20,
            command=lambda: self._show_filter_options(be, db)
        ).grid(row=0, column=4, pady=20, padx=4)

        ctk.CTkButton(
            self.top_frame_left, text='Clear Search / Filters',
            font=ctk.CTkFont(family="Inter", size=15),
            fg_color='transparent', border_color='gray60', border_width=2, corner_radius=20, width=25,
            command=lambda: self._clear_search_filters(db)
        ).grid(row=0, column=5, pady=20, padx=4)

        # ---- Initial Data Load ----
        self.data = db.get_all_expense()
        self._show_expenses(self.data, db)

    def refresh_data(self):
        """
        View screen ke saare widgets destroy karke __init__ dobara call karta hai.
        need_update["view_expense"] == True hone par change_color() se call hota hai.
        """
        for widget in view_expenses.winfo_children():
            widget.destroy()
        need_update["view_expense"] = False
        self.__init__()

    # ------------------------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------------------------

    def _show_expenses(self, data, db):
        """
        Expense rows table mein render karta hai (paginated — 20 at a time).
        Har row mein: Date, Note, Category, Amount aur Select button hota hai.
        Pagination ke liye "Load More" button bhi render hota hai.
        """
        def create_frame(idx, start, end, data2=None):
            if data2 is None:
                data2 = data
            for index, (id_x, date, desc, cat, amt) in enumerate(data[start:end]):
                row_frame = ctk.CTkFrame(self.rows_frame, fg_color="#21242d", corner_radius=5)
                row_frame.grid(row=idx, column=0, columnspan=5, sticky="ew", pady=1)
                row_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1, uniform="column")

                desc_label = ctk.CTkLabel(row_frame, text=desc.capitalize(), text_color="white", wraplength=100, justify="left")
                ctk.CTkLabel(row_frame, text=date, text_color="white").grid(row=0, column=0, padx=20, pady=10, sticky="w")
                desc_label.grid(row=0, column=1, padx=20, pady=10, sticky="w")
                ctk.CTkLabel(row_frame, text=cat.capitalize(), text_color="white").grid(row=0, column=2, padx=20, pady=10, sticky="w")
                ctk.CTkLabel(row_frame, text=amt, text_color="#e74c3c", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=(20, 10), pady=10, sticky="w")

                btn = ctk.CTkButton(row_frame, text="Select", font=ctk.CTkFont(weight='bold'), width=20, corner_radius=20)
                btn.grid(row=0, column=4, padx=(0, 20), pady=10, sticky='w')
                self.all_rows[idx] = [btn, row_frame, id_x]
                btn.configure(command=lambda id=id_x, i=idx: self._select_button(i, id))
                idx += 1
            return idx

        last_row = create_frame(self.min, 0, self.max)

        def calling_above_fun():
            if self.load_frame:
                self.load_frame.destroy()
            self.min += 20
            self.max += 20
            idx = self.max
            fresh_data = db.get_all_expense()
            last = create_frame(idx, self.min, self.max, fresh_data)
            render_load_frame(last)

        def render_load_frame(row_no):
            self.load_frame = ctk.CTkFrame(self.rows_frame, fg_color="black", corner_radius=5)
            self.load_frame.grid(row=row_no, column=0, columnspan=5, sticky="ew", pady=1)
            self.load_frame.pack_propagate(True)
            ctk.CTkButton(self.load_frame, text="Load more", command=calling_above_fun).pack(anchor='center', pady=3)

        render_load_frame(last_row)

    def _clear_expenses_row(self):
        """Rows frame ke saare widgets destroy karta hai aur all_rows dict clear karta hai."""
        if self.rows_frame.winfo_children():
            for widget in self.rows_frame.winfo_children():
                widget.destroy()
            self.all_rows.clear()

    def _select_button(self, i, id_x):
        """
        Row select/deselect logic handle karta hai.
        - Same row dobara click → deselect (button text "Select" reset, id_x None).
        - Alag row click → purana deselect, naya select.
        """
        if self.all_rows[i][0] == self.previous_selected:
            self.previous_selected.configure(text="Select")
            self.id_x = None
            self.previous_selected = None
            return

        if self.previous_selected:
            if self.previous_selected.winfo_exists():
                self.previous_selected.configure(text="Select")

        self.all_rows[i][0].configure(text="Selected")
        self.previous_selected = self.all_rows[i][0]
        self.selected_row = self.all_rows[i][1]
        self.id_x = id_x

    def _search_expense(self, src, be):
        """
        Search bar se input lekar backend.search_exp() call karta hai.
        Results se rows refresh karta hai.
        """
        data = be.search_exp(src)
        self._clear_expenses_row()
        self._show_expenses(data, database.database_file())

    def _clear_search_filters(self, db):
        """Search/filter clear karke saari expenses dobara load karta hai."""
        self._clear_expenses_row()
        data = db.get_all_expense()
        self._show_expenses(data, db)

    def _delete_exp(self, db):
        """
        Selected row ka expense delete karta hai.
        Agar koi row select nahi hai to error popup dikhata hai.
        Delete hone par need_update flags set hote hain.
        """
        if self.id_x:
            db.delete_expense(self.id_x)
            self.selected_row.destroy()
            self.max -= 1
            self.id_x = None
        else:
            top = ctk.CTkToplevel()
            width, heigth = 300, 250
            screen_width = app.winfo_screenwidth()
            screen_height = app.winfo_screenheight()
            center_x = int((screen_width - width) / 2)
            center_y = int((screen_height - heigth) / 2)
            top.geometry(f"{width}x{heigth}+{center_x}+{center_y}")
            top.transient(app)
            ctk.CTkLabel(
                top,
                text="Row to select kar \nghadhe....\n Teri maan ne tuje\n kya soch kar paida kiya ?",
                font=("Arial", 15), text_color='red'
            ).pack(padx=5, pady=5, anchor='center')

        need_update["dashboard"] = True
        need_update["report_frame"] = True
        need_update["view_expense"] = True

    def _update_row(self, db, be):
        """
        Selected row ka expense update karne ke liye popup form dikhata hai.
        Form mein current data pre-filled hota hai.
        Update button press karne par _update_row_inner() se backend call hota hai.
        Agar koi row select nahi hai to error message dikhata hai.
        """
        def update_row_inner(id_x, date, note, cate, amt):
            if be.update_exp(id_x, date, note, cate, amt):
                widgets = self.selected_row.winfo_children()
                widgets[0].configure(text=note)
                widgets[1].configure(text=date)
                widgets[2].configure(text=cate)
                widgets[3].configure(text=amt)
                top.destroy()
            else:
                ctk.CTkLabel(
                    top, text="Gadhe correct data \ndaal.....",
                    font=("Arial", 12), text_color='red'
                ).grid(row=5, column=0, padx=5, pady=5, sticky='w')

        top = ctk.CTkToplevel()
        width, heigth = 300, 250
        screen_width = app.winfo_screenwidth()
        screen_height = app.winfo_screenheight()
        center_x = int((screen_width - width) / 2)
        center_y = int((screen_height - heigth) / 2)
        top.geometry(f"{width}x{heigth}+{center_x}+{center_y}")
        top.transient(app)

        if self.id_x:
            data = db.get_id_data(self.id_x)
            ctk.CTkLabel(top, text="Date", anchor='w', font=ctk.CTkFont(family='Inter', size=15)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
            date = ctk.CTkEntry(top, width=150, border_color='gray60')
            date.grid(row=0, column=1, pady=5, sticky='w')

            ctk.CTkLabel(top, text="Description", anchor='w', font=ctk.CTkFont(family='Inter', size=15)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
            note = ctk.CTkEntry(top, width=150, border_color='gray60')
            note.grid(row=1, column=1, pady=5, sticky='w')

            ctk.CTkLabel(top, text="Category", anchor='w', font=ctk.CTkFont(family='Inter', size=15)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
            values = be.get_categories()
            cate = ctk.CTkComboBox(top, values=values)
            cate.grid(row=2, column=1, pady=5, sticky='w')

            ctk.CTkLabel(top, text="Amount", anchor='w', font=ctk.CTkFont(family='Inter', size=15)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
            amt = ctk.CTkEntry(top, width=150, border_color='gray60')
            amt.grid(row=3, column=1, pady=5, sticky='w')

            # Pre-fill with existing data
            date.insert(0, data[1])
            note.insert(0, data[2])
            cate.set(data[3])
            amt.insert(0, data[4])

            ctk.CTkButton(
                top, text="Update", width=70,
                command=lambda: update_row_inner(self.id_x, date.get(), note.get(), cate.get(), amt.get())
            ).grid(row=4, column=0, sticky='w', padx=5, pady=5)

            need_update["dashboard"] = True
            need_update["report_frame"] = True
            need_update["view_expense"] = True
        else:
            ctk.CTkLabel(
                top, text="Please Select a row \nFirst",
                font=("Arial", 15), text_color='red'
            ).pack(padx=10, pady=10, anchor='center')

    def _show_filter_options(self, be, db):
        """
        Right panel mein filter type buttons dikhata hai:
        - Date Range → _get_filter(1)
        - Amount Range → _get_filter(3)
        Done button se filter panel clear hota hai.
        """
        if self.top_frame_right.winfo_children():
            for widget in self.top_frame_right.winfo_children() + self.bottom_frame_right.winfo_children():
                widget.destroy()

        ctk.CTkButton(
            self.top_frame_right, text="Date Range", fg_color="transparent",
            font=ctk.CTkFont(family='Inter', size=15), anchor='w',
            command=lambda: self._get_filter(1, be, db)
        ).grid(row=0, column=0, pady=5, sticky='w', padx=5)

        ctk.CTkButton(
            self.top_frame_right, text="Amount Range", fg_color="transparent",
            font=ctk.CTkFont(family='Inter', size=15), anchor='w',
            command=lambda: self._get_filter(3, be, db)
        ).grid(row=2, column=0, pady=5, sticky='w', padx=5)

        self._filter_done_button()

    def _get_filter(self, val, be, db):
        """
        Filter type ke hisaab se input fields render karta hai center_frame_right mein.
        val=1 → Date Range (from_date, to_date)
        val=3 → Amount Range (min_amt, max_amt)
        """
        if self.center_frame_right.winfo_children():
            for widget in self.center_frame_right.winfo_children():
                widget.destroy()

        if val == 1:
            ctk.CTkLabel(self.center_frame_right, text="From", font=ctk.CTkFont(family='Inter', size=15), anchor='w').pack(padx=5, anchor='w')
            from_date = ctk.StringVar()
            ctk.CTkEntry(self.center_frame_right, corner_radius=10, width=170, textvariable=from_date).pack(padx=5, pady=5, anchor='w')
            ctk.CTkLabel(self.center_frame_right, text="To", font=ctk.CTkFont(family='Inter', size=15), anchor='w').pack(padx=5, anchor='w')
            to_date = ctk.StringVar()
            ctk.CTkEntry(self.center_frame_right, corner_radius=10, width=170, font=ctk.CTkFont(family='Inter', size=15), textvariable=to_date).pack(padx=5, pady=5, anchor='w')
            ctk.CTkButton(
                self.center_frame_right, text="Add", font=ctk.CTkFont(family='Inter', size=15),
                command=lambda: self._get_filtered_data(val, from_date.get(), to_date.get(), be, db)
            ).pack(padx=5, pady=10, anchor='w')

        elif val == 3:
            ctk.CTkLabel(self.center_frame_right, text="Min Amount", font=ctk.CTkFont(family='Inter', size=15), anchor='w').pack(padx=5, anchor='w')
            from_amt = ctk.StringVar()
            ctk.CTkEntry(self.center_frame_right, corner_radius=10, width=170, textvariable=from_amt).pack(padx=5, pady=5, anchor='w')
            ctk.CTkLabel(self.center_frame_right, text="Max Amount", font=ctk.CTkFont(family='Inter', size=15), anchor='w').pack(padx=5, anchor='w')
            to_amt = ctk.StringVar()
            ctk.CTkEntry(self.center_frame_right, corner_radius=10, width=170, font=ctk.CTkFont(family='Inter', size=15), textvariable=to_amt).pack(padx=5, pady=5, anchor='w')
            ctk.CTkButton(
                self.center_frame_right, text="Add", font=ctk.CTkFont(family='Inter', size=15),
                command=lambda: self._get_filtered_data(val, from_amt.get(), to_amt.get(), be, db)
            ).pack(padx=5, pady=10, anchor='w')

    def _get_filtered_data(self, val, val1, val2, be, db):
        """
        Filter apply karta hai aur filtered results table mein dikhata hai.
        val=1 → backend.get_date_between() se date range filter
        val=3 → db.get_data_between_amt_range() se amount range filter
        """
        if val == 1:
            self._clear_expenses_row()
            data = be.get_date_between(val1, val2)
            if data == False:
                ctk.CTkLabel(
                    self.center_frame_right, text="Gadhe correct date daal",
                    font=("Arial", 12), text_color='red'
                ).pack(padx=3, pady=3)
            else:
                self._show_expenses(data, db)
        elif val == 3:
            self._clear_expenses_row()
            data = db.get_data_between_amt_range(val1, val2)
            self._show_expenses(data, db)

    def _filter_done_button(self):
        """
        Filter panel ke bottom mein "Done" button render karta hai.
        Click karne par top/center/bottom right frame ke saare widgets clear hote hain.
        """
        def clear_all():
            for i in self.top_frame_right.winfo_children() + self.center_frame_right.winfo_children() + self.bottom_frame_right.winfo_children():
                i.destroy()

        ctk.CTkButton(
            self.bottom_frame_right, text="Done",
            font=ctk.CTkFont(family='Inter', size=15), command=clear_all
        ).pack(padx=5, pady=5, anchor='w')

    # ==========================================================================
    # CLASS FLOW SUMMARY — view_expenses_class
    # ==========================================================================
    # 1. User "View Expenses" click kare to change_color() se view_expenses_class()
    #    ek baar initialize hota hai (lazy loading).
    # 2. __init__ layout banata hai:
    #    - Left panel: Search bar + action buttons (Search, Update, Delete,
    #      Filter, Clear) + header row + scrollable rows frame.
    #    - Right panel: 3 sub-frames (top, center, bottom) — yahan filter UI
    #      dynamically render hoti hai.
    # 3. Initial load mein db.get_all_expense() se data aata hai aur
    #    _show_expenses() se rows render hoti hain (20 at a time, "Load More" button).
    # 4. Row Select:
    #    - User "Select" button click kare → _select_button() se self.id_x set hota hai.
    #    - Same button dobara click kare → deselect ho jaata hai.
    # 5. Search: _search_expense() → backend.search_exp() →
    #    date/category/note ke basis par DB query → results re-render.
    # 6. Filter:
    #    - "Filter" button → _show_filter_options() → right panel mein
    #      "Date Range" aur "Amount Range" buttons dikhte hain.
    #    - Type select karo → _get_filter() → input fields render hote hain.
    #    - "Add" press karo → _get_filtered_data() → filtered rows dikhti hain.
    #    - "Done" → panel clear ho jaata hai.
    # 7. Delete: _delete_exp() → db.delete_expense(id_x) → row destroy.
    # 8. Update: _update_row() → CTkToplevel popup with pre-filled form →
    #    update_row_inner() → be.update_exp() → row labels update in-place.
    # 9. need_update flags: Delete/Update ke baad dashboard, report_frame,
    #    view_expense ke flags True set hote hain taaki woh refresh hon.
    # ==========================================================================


# ==============================================================================
# CLASS: report_class
# ==============================================================================
class report_class():
    """
    "Reports" screen — expense analytics dikhata hai:
    - 4 summary cards (total, monthly, top category, avg monthly)
    - Pie chart (category-wise, month selectable)
    - Top 5 expenses table (month selectable)
    - Bar chart (monthly totals for full year)
    - Line chart (daily spending trend, month selectable)
    """

    # ------------------------------------------------------------------
    # PUBLIC METHODS
    # ------------------------------------------------------------------

    def __init__(self):
        """
        Reports screen ke saare analytics widgets banata hai.
        Agar database empty ho to sirf error message dikhata hai.
        """
        be = backend.report()
        db = database.database_file()

        if db.is_table_empty() == 0:
            ctk.CTkLabel(
                reports_frame,
                text="Database is empty. Please try to add some expenses....",
                fg_color='red', font=("Arial", 40, "bold")
            ).pack(anchor='center', pady=100)
            return

        frame = ctk.CTkScrollableFrame(reports_frame, fg_color="transparent")
        frame.pack(fill='both', expand='true')

        current_month = datetime.now().month
        months = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December']

        self._build_summary_cards(frame, db)
        self._build_pie_and_top_expenses(frame, db, be, months, current_month)
        self._build_bar_chart(frame, db, months)
        self._build_line_chart(frame, db, months, current_month)

    def refresh_data(self):
        """
        Reports frame ke saare widgets destroy karke __init__ dobara call karta hai.
        need_update["report_frame"] == True hone par call hota hai.
        """
        for widget in reports_frame.winfo_children():
            widget.destroy()
        need_update["report_frame"] = False
        self.__init__()

    # ------------------------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------------------------

    def _build_summary_cards(self, parent, db):
        """
        Top section mein 4 summary cards banata hai:
        Total Expense | This Month Total | Top Category | Avg Monthly Expense
        """
        tot_bal_frame_p = ctk.CTkFrame(parent, fg_color="gray20", corner_radius=10, height=200)
        tot_bal_frame_p.pack(padx=20, pady=20)

        card_configs = [
            ("Total Expense",           db.get_total_expense()),
            ("This Month Total Expense", db.current_month_total_expense()),
            ("Top Category",            None),
            ("Average Monthly Expense", db.average_monthly_expense()),
        ]

        top = db.get_highest_category_total()

        for col, (label_text, val) in enumerate(card_configs):
            card = ctk.CTkFrame(
                tot_bal_frame_p, fg_color="gray30", corner_radius=10,
                border_color='gray40', border_width=2, height=150, width=250
            )
            card.grid(row=0, column=col, padx=10, pady=15)
            card.pack_propagate(False)

            tot_font = ctk.CTkFont(family="Inter", size=20)
            amt_font = ctk.CTkFont(family="Inter", size=35, weight='bold')

            ctk.CTkLabel(card, text=label_text, text_color="gray80", font=tot_font).pack(pady=(25, 20))

            if label_text == "Top Category":
                display_val = f"{top[0].capitalize()}\n{top[1]}"
            else:
                display_val = val

            ctk.CTkLabel(card, text=display_val, text_color="#2ECC71", font=amt_font).pack()

    def _build_pie_and_top_expenses(self, parent, db, be, months, current_month):
        """
        Two-column layout:
        - Left: Pie chart (category-wise) + month selector buttons
        - Right: Top 5 expenses table + month selector buttons
        """
        chart_frame_1 = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=10, height=500)
        chart_frame_1.pack(padx=15, fill='x')
        chart_frame_1.pack_propagate(False)

        # Left side — Pie chart
        left_frame = ctk.CTkFrame(chart_frame_1, width=550, fg_color='transparent')
        left_frame.pack(side='left', fill='y')
        left_frame.pack_propagate(False)

        upper_left_frame = ctk.CTkFrame(left_frame, height=420, fg_color="transparent")
        upper_left_frame.pack(fill='x')
        upper_left_frame.pack_propagate(False)

        bottom_left_frame = ctk.CTkFrame(left_frame, fg_color='transparent')
        bottom_left_frame.pack(fill='both', pady=5)
        bottom_left_frame.pack_propagate(False)

        def show_pie_chart(data, month=None):
            for widget in upper_left_frame.winfo_children():
                widget.destroy()
            plt.rcParams.update({'font.size': 10, 'text.color': 'white', 'axes.labelcolor': 'white'})
            totals = {}
            for row in data:
                category = row[0].capitalize()
                amount = float(row[1])
                totals[category] = totals.get(category, 0) + amount
            total_val = sum(totals.values())
            sorted_data = sorted(totals.items(), key=lambda x: x, reverse=True)
            labels = [f"{x[0]} : ₹{int(x[1])} ({(int(x[1])/total_val)*100:.1f}%)" for x in sorted_data]
            values = [x[1] for x in sorted_data]
            fig, ax = plt.subplots(figsize=(5, 6), facecolor="#333333")
            ax.set_facecolor("#333333")
            colors_palette = plt.get_cmap('Dark2').colors
            wedges, _ = ax.pie(values, startangle=140, radius=1.2, colors=colors_palette)
            ax.legend(wedges, labels, title="Expenses", loc="center left", prop={'size': 9},
                      bbox_to_anchor=(1, 0, 0.5, 1), facecolor="#2B2B2B", edgecolor="white")
            current = month if month else datetime.now().strftime("%B")
            ax.set_title(f"Expense by \nCategory ({current})", fontweight='bold', pad=20)
            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=upper_left_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            plt.close(fig)

        def get_new_data_for_pie_chart(month, button):
            data = be.get_month_data_class(month[:3], 1)
            for btn in buttons:
                btn.configure(fg_color='transparent')
            button.configure(fg_color="#3B8ED0")
            show_pie_chart(data, month)

        # Initial pie chart — all time data
        data = db.get_category_totals()
        show_pie_chart(data)

        # Month selector buttons for pie chart
        buttons = []
        for i in range(12):
            r = 0
            j = i
            if i >= 6:
                r = 1
                j -= 6
            color = "#3B8ED0" if i == (current_month - 1) else 'transparent'
            btn = ctk.CTkButton(
                bottom_left_frame, text=months[i],
                font=ctk.CTkFont(family='Inter', size=16), fg_color=color, width=70
            )
            btn.grid(row=r, column=j, padx=5, pady=4)
            btn.configure(command=lambda but=btn, mon=months[i]: get_new_data_for_pie_chart(mon, but))
            buttons.append(btn)

        # Divider
        ctk.CTkFrame(chart_frame_1, width=2, fg_color='gray60').pack(side='left', fill='y', padx=5, pady=5)

        # Right side — Top 5 expenses table
        right_frame = ctk.CTkFrame(chart_frame_1, width=560)
        right_frame.pack(fill='both', side='right')
        right_frame.pack_propagate(False)

        top_frame = ctk.CTkFrame(right_frame, fg_color="transparent", height=420)
        top_frame.pack(fill='x')
        top_frame.pack_propagate(False)

        self.table_title = ctk.CTkLabel(
            top_frame, text="Top Expenses()",
            font=ctk.CTkFont(family='Inter', size=20, weight='bold')
        )
        self.table_title.pack(pady=4, anchor='center')

        header_frame = ctk.CTkFrame(top_frame, fg_color="#2b2e3b", height=30, corner_radius=10)
        header_frame.pack(fill='x', padx=10, pady=2)
        header_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")
        for col, text in enumerate(["Date", "Note", "Category", "Amount"]):
            ctk.CTkLabel(
                header_frame, text=text,
                font=ctk.CTkFont(family="Inter", size=13, weight="bold"),
                text_color="#9da1aa"
            ).grid(row=0, column=col, pady=10, sticky="w", padx=20)

        rows_frame = ctk.CTkFrame(top_frame, fg_color="gray20", height=450, corner_radius=10)
        rows_frame.pack(fill='x', padx=10)
        rows_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")

        def show_top_expenses(data, month=None):
            for widget in rows_frame.winfo_children():
                widget.destroy()
            current = datetime.now().strftime("%B")
            title = f"Top Expenses({month if month else current})"
            self.table_title.configure(text=title)
            for index, (date, desc, cat, amt) in enumerate(data):
                row_bg = "#21242d" if index % 2 == 0 else "transparent"
                row_frame = ctk.CTkFrame(rows_frame, fg_color=row_bg, corner_radius=5)
                row_frame.grid(row=index, column=0, columnspan=5, sticky="ew", pady=1)
                row_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="column")
                desc_label = ctk.CTkLabel(row_frame, text=desc.capitalize(), text_color="white", wraplength=100, justify="left")
                ctk.CTkLabel(row_frame, text=date, text_color="white").grid(row=0, column=0, padx=10, pady=10, sticky="w")
                desc_label.grid(row=0, column=1, padx=10, pady=10, sticky="w")
                ctk.CTkLabel(row_frame, text=cat.capitalize(), text_color="white").grid(row=0, column=2, padx=30, pady=10, sticky="w")
                ctk.CTkLabel(row_frame, text=amt, text_color="#e74c3c", font=ctk.CTkFont(weight="bold")).grid(row=0, column=3, padx=(30, 10), pady=10, sticky="w")

        def get_new_data_2(month, button):
            data = be.get_month_data_class(month[:3], 2)
            for btn in buttons2:
                btn.configure(fg_color='transparent')
            button.configure(fg_color="#3B8ED0")
            show_top_expenses(data, month)

        # Initial top expenses load
        data = db.get_top_expenses("%Apr 26")
        show_top_expenses(data)

        # Month selector buttons for top expenses
        buttons2 = []
        bottom_right_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        bottom_right_frame.pack(fill='both')
        bottom_right_frame.grid_propagate(False)

        for i in range(12):
            r = 0
            j = i
            if i >= 6:
                r = 1
                j -= 6
            color = "#3B8ED0" if i == (current_month - 1) else 'transparent'
            btn = ctk.CTkButton(
                bottom_right_frame, text=months[i],
                font=ctk.CTkFont(family='Inter', size=16), fg_color=color, width=70
            )
            btn.grid(row=r, column=j, padx=5, pady=4)
            btn.configure(command=lambda but=btn, mon=months[i]: get_new_data_2(mon, but))
            buttons2.append(btn)

    def _build_bar_chart(self, parent, db, months):
        """
        Full year (2026) ka monthly total expense bar chart banata hai.
        Har bar ke upar amount label bhi dikhata hai.
        """
        barchart_frame = ctk.CTkFrame(
            parent, fg_color="gray20", corner_radius=10,
            height=450, border_color='gray60', border_width=2
        )
        barchart_frame.pack(padx=30, fill='x', pady=20)
        barchart_frame.pack_propagate(False)

        bar_chart_data = db.get_all_month_total_exp()
        months_seq = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        x_labels = []
        y_values = []
        for m in months_seq:
            x_labels.append(m)
            val = bar_chart_data.get(m, 0.0)
            y_values.append(0 if val[0] is None else float(val[0]))

        plt.style.use('dark_background')
        fig, ax = plt.subplots(figsize=(8, 4))
        fig.patch.set_facecolor("#333333")
        ax.set_facecolor("#333333")

        colors = ["#4ECDC4", "#45B7D1", "#F7B267", "#FF6B6B", "#C77DFF"]
        for i, val in enumerate(y_values):
            ax.bar(x_labels[i], val, color=colors[i % len(colors)], edgecolor='white', alpha=0.9)

        for i, val in enumerate(y_values):
            if val > 0:
                ax.text(i, val + (max(y_values) * 0.01), f"₹{val:,.0f}", ha='center', color='white', fontsize=9, fontweight='bold')

        ax.set_title("Monthly Total Expenses (2026)", color='white', fontsize=12, fontweight='bold', pad=20)
        ax.set_ylabel("Total Amount (₹)", color='white', fontsize=10)
        ax.tick_params(axis='x', colors='white')
        ax.tick_params(axis='y', colors='white')
        ax.grid(axis='y', linestyle='--', alpha=0.3)
        plt.subplots_adjust(left=0.1, right=0.95, top=0.85, bottom=0.15)

        canvas = FigureCanvasTkAgg(fig, master=barchart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        plt.close(fig)

    def _build_line_chart(self, parent, db, months, current_month):
        """
        Daily spending trend ka line chart banata hai (default: current month).
        Right side mein month selector buttons hain.
        Hover karne par mplcursors se tooltip dikhta hai (date + amount).
        """
        linechart_frame = ctk.CTkFrame(
            parent, fg_color="gray20", corner_radius=10,
            height=450, border_color='gray60', border_width=2
        )
        linechart_frame.pack(padx=30, fill='x', pady=20)
        linechart_frame.pack_propagate(False)

        left_frame_linechart = ctk.CTkFrame(linechart_frame, width=950)
        left_frame_linechart.pack(side='left', fill='y')
        left_frame_linechart.pack_propagate(False)

        right_frame_linechart = ctk.CTkFrame(linechart_frame, width=150)
        right_frame_linechart.pack(side='left', fill='y')
        right_frame_linechart.pack_propagate(False)

        def show_line_chart(data, month_name, year):
            for widget in left_frame_linechart.winfo_children():
                widget.destroy()
            if year is None:
                year = datetime.now().year
            try:
                month_num = list(calendar.month_name).index(month_name.capitalize())
            except ValueError:
                month_num = datetime.now().month
            _, num_days = calendar.monthrange(year, month_num)
            days = [str(i).zfill(2) for i in range(1, num_days + 1)]
            amounts = [float(data.get(d, 0)) for d in days]

            fig, ax = plt.subplots(figsize=(10, 4), facecolor="#212121")
            ax.set_facecolor("#212121")
            line_plot = ax.plot(days, amounts, color='#45B7D1', marker='o', markersize=4, linewidth=2, label="Expenses")
            ax.fill_between(days, amounts, color='#45B7D1', alpha=0.2)
            ax.set_title(f"Spending Trends - {month_name} {year}", color='white', pad=20, fontsize=14)
            ax.set_xticks(range(len(days)))
            ax.set_xticklabels(days, color='white', fontsize=7, rotation=45)
            ax.tick_params(axis='y', colors='white', labelsize=9)
            ax.grid(True, linestyle='--', alpha=0.1)
            for spine in ax.spines.values():
                spine.set_visible(False)

            cursor = mplcursors.cursor(line_plot, hover=True)
            @cursor.connect("add")
            def on_hover(sel):
                idx = int(sel.index)
                sel.annotation.set(
                    text=f"Date: {days[idx]} {month_name}\nAmount: ₹{amounts[idx]}",
                    color="white", fontweight="bold"
                )
                sel.annotation.get_bbox_patch().set(fc="#1F6AA5", alpha=0.9, boxstyle="round,pad=0.5")

            plt.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=left_frame_linechart)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
            plt.close(fig)

        def get_month_daily_data(btn, month):
            month_pattern = f"%{month[:3]} {datetime.now().strftime('%y')}"
            data = db.get_daily_expenses_for_month(month_pattern)
            for i in buttons3:
                i.configure(fg_color="transparent")
            btn.configure(fg_color="#3B8ED0")
            show_line_chart(data, month, 2026)

        # Month selector buttons for line chart
        buttons3 = []
        for i in range(12):
            color = "#3B8ED0" if i != current_month - 1 else "#3B8ED0"
            btn = ctk.CTkButton(
                right_frame_linechart, text=months[i],
                fg_color=color, font=ctk.CTkFont(family="inter", size=15)
            )
            btn.pack(pady=5)
            btn.configure(command=lambda but=btn, month=months[i]: get_month_daily_data(but, month))
            buttons3.append(btn)

        # Initial line chart for current month
        pattern = f"%{datetime.now().strftime('%b %y')}"
        data = db.get_daily_expenses_for_month(pattern)
        month_name = datetime.now().strftime("%B")
        show_line_chart(data, month_name, 2026)

    # ==========================================================================
    # CLASS FLOW SUMMARY — report_class
    # ==========================================================================
    # 1. User "Reports" click kare to change_color() se report_class() ek baar
    #    initialize hota hai. Agar DB empty ho to error message dikhta hai.
    # 2. Saara content ek CTkScrollableFrame mein render hota hai.
    # 3. _build_summary_cards(): 4 stat cards — total expense, current month,
    #    top category (naam + amount), average monthly expense.
    # 4. _build_pie_and_top_expenses(): Do columns:
    #    - Left: Category-wise pie chart. Neeche month selector buttons hain.
    #      Default: all-time data. Month click karne par be.get_month_data_class()
    #      se selected month ka data aata hai aur pie refresh hoti hai.
    #    - Right: Top 5 expensive entries table. Month selector buttons.
    #      Default: current month. Month click karne par
    #      be.get_month_data_class(month, 2) se data aata hai.
    # 5. _build_bar_chart(): db.get_all_month_total_exp() se Jan-Dec 2026 ka
    #    monthly total nikalta hai aur colorful bar chart banata hai.
    # 6. _build_line_chart(): Default current month ka daily spending trend.
    #    - Right side mein 12 month buttons hain.
    #    - Month click → get_month_daily_data() → db.get_daily_expenses_for_month()
    #      → show_line_chart() se naya chart render hota hai.
    #    - mplcursors se hover tooltip bhi attach hoti hai.
    # 7. Jab expense add/delete/update ho, need_update["report_frame"] = True set
    #    hota hai. Next visit par refresh_data() se poora screen rebuild hota hai.
    # ==========================================================================


# ==============================================================================
# CLASS: setting_class
# ==============================================================================
class setting_class():
    """
    "Settings" screen — 3 features:
    1. Export Data → Excel/CSV file mein save karo
    2. Add New Category → expense ke liye naya category add karo
    3. Reset App → saare expenses aur categories delete karo
    """

    # ------------------------------------------------------------------
    # PUBLIC METHODS
    # ------------------------------------------------------------------

    def __init__(self):
        """Settings screen ke saare widgets banata hai."""
        global new_category_added
        db = database.database_file()

        # ---- Export Data ----
        ctk.CTkLabel(
            settings_frame, text="Export Data",
            font=ctk.CTkFont(family='Inter', size=15)
        ).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        ctk.CTkButton(
            settings_frame, text="Export",
            font=ctk.CTkFont(family='Inter', size=15),
            command=lambda: self._export_data(db)
        ).grid(row=0, column=2, padx=5, pady=5, sticky='w')

        # ---- Add New Category ----
        ctk.CTkLabel(
            settings_frame, text='Add new category',
            font=ctk.CTkFont(family='Inter', size=15)
        ).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        new_category = ctk.CTkEntry(
            settings_frame, placeholder_text='Add new category',
            font=ctk.CTkFont(family='Inter', size=15)
        )
        new_category.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        ctk.CTkButton(
            settings_frame, text="Add",
            font=ctk.CTkFont(family='Inter', size=15),
            command=lambda: self._add_remove_category(new_category.get().lower(), new_category, db)
        ).grid(row=1, column=2, padx=5, pady=5, sticky='w')
        new_category_added = True

        # ---- Reset App ----
        ctk.CTkLabel(
            settings_frame, text="Reset the app",
            font=ctk.CTkFont(family='Inter', size=15)
        ).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        ctk.CTkButton(
            settings_frame, text="Reset",
            font=ctk.CTkFont(family='Inter', size=15),
            command=lambda: self._delete_all(db)
        ).grid(row=2, column=2, padx=5, pady=5, sticky='w')

    # ------------------------------------------------------------------
    # PRIVATE HELPER METHODS
    # ------------------------------------------------------------------

    def _show_message(self, msg, c):
        """Generic popup message dikhata hai given text aur color ke saath."""
        top = ctk.CTkToplevel()
        width, heigth = 300, 250
        screen_width = app.winfo_screenwidth()
        screen_height = app.winfo_screenheight()
        center_x = int((screen_width - width) / 2)
        center_y = int((screen_height - heigth) / 2)
        top.geometry(f"{width}x{heigth}+{center_x}+{center_y}")
        top.transient(app)
        ctk.CTkLabel(top, text=msg, font=("Arial", 20), text_color=c).pack(padx=5, pady=5, anchor='center')

    def _export_data(self, db):
        """
        Saari expenses ko DataFrame mein convert karke user ke chosen path par
        Excel (.xlsx) ya CSV (.csv) mein export karta hai.
        """
        raw_data = db.get_all_expense()
        if not raw_data:
            self._show_message("No data\navailable", 'red')
            return
        data = pd.DataFrame(raw_data, columns=["ID", "Date", "Note", "Category", "Amount"])
        filepath = filedialog.asksaveasfilename(
            defaultextension='.xlsx',
            filetypes=[("Excel File", "*.xlsx"), ("CSV File", "*.csv")],
            title="Export Data"
        )
        if filepath:
            if filepath.endswith(".csv"):
                data.to_csv(filepath, index=False)
            else:
                data.to_excel(filepath, index=False, engine="openpyxl")
        self._show_message("Data exported\nsuccessfully", 'green')

    def _add_remove_category(self, name, entry_widget, db):
        """
        Naya category DB mein add karta hai.
        Empty name hone par error message dikhata hai.
        Success par entry field clear karta hai.
        """
        if name == "":
            self._show_message("Please add a category", 'red')
            return
        db.add_category(name)
        entry_widget.delete(0, 'end')
        self._show_message("Category is Added", 'green')

    def _delete_all(self, db):
        """
        Saari expenses aur categories delete karta hai (full reset).
        need_update flags True set karta hai taaki baaki screens refresh hon.
        """
        db.delete_all_expenses()
        db.delete_all_cartegories()
        self._show_message("All app has been reset.\nAll expenses and categories are\nDeleted...", 'red')
        need_update["dashboard"] = True
        need_update['report_frame'] = True
        need_update['view_expense'] = True

    # ==========================================================================
    # CLASS FLOW SUMMARY — setting_class
    # ==========================================================================
    # 1. User "Settings" click kare to change_color() se setting_class() ek baar
    #    initialize hota hai.
    # 2. 3 rows grid layout mein render hoti hain:
    #    Row 0 — Export: "Export" button click karo → _export_data() →
    #             db.get_all_expense() → pandas DataFrame → filedialog se path chuno
    #             → .xlsx ya .csv mein save. Success/fail popup dikhta hai.
    #    Row 1 — Add Category: Entry field mein naam likho, "Add" click karo →
    #             _add_remove_category() → db.add_category() → entry clear.
    #             new_category_added = True set hota hai global scope mein taaki
    #             add_expenses_class.change_categories() call ho sake.
    #    Row 2 — Reset: "Reset" click karo → _delete_all() →
    #             db.delete_all_expenses() + db.delete_all_cartegories() →
    #             need_update flags True → popup.
    # 3. _show_message() ek reusable helper hai jo CTkToplevel popup dikhata hai.
    # ==========================================================================


# ==============================================================================
# APP INITIALIZATION & NAVIGATION SETUP
# ==============================================================================

ctk.set_appearance_mode('dark')
app = ctk.CTk()

# ---- Window Centering ----
width = 1350
heigth = 600
screen_width = app.winfo_screenwidth()
screen_height = app.winfo_screenheight()
center_x = int((screen_width - width) / 2)
center_y = int((screen_height - heigth) / 2)
app.geometry(f"{width}x{heigth}+{center_x}+{center_y}")
app.title("This BRP Expense Tracker")

# ---- Left Sidebar (Navigation Menu) ----
menu_frame = ctk.CTkFrame(app, fg_color='grey20', width=200)
menu_frame.pack(side='left', fill='y')
menu_frame.pack_propagate(False)
ctk.CTkLabel(menu_frame, text="BRP's\nExpense\nTracker App", font=("Times New Roman", 30, "italic")).pack()

# ---- Right Content Area ----
# Saare 5 screens ek ke upar ek grid mein rakhe hain.
# change_color() se relevant frame ko .tkraise() karke upar laya jaata hai.
right_frame = ctk.CTkFrame(app)
right_frame.pack(side='right', fill='both', expand=True)
right_frame.pack_propagate(False)
right_frame.grid_columnconfigure(0, weight=1)
right_frame.grid_rowconfigure(0, weight=1)

# ---- Screen Frames ----
dashboard_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
dashboard_frame.grid(sticky='nsew', row=0, column=0)

add_expenses = ctk.CTkFrame(right_frame, fg_color="transparent")
add_expenses.grid(sticky='nsew', row=0, column=0)
add_expenses.grid_propagate(False)

view_expenses = ctk.CTkFrame(right_frame, fg_color="transparent")
view_expenses.grid(sticky='nsew', row=0, column=0)
view_expenses.grid_propagate(False)

reports_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
reports_frame.grid(sticky='nsew', row=0, column=0)
reports_frame.grid_propagate(False)

settings_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
settings_frame.grid(sticky='nsew', row=0, column=0)
settings_frame.grid_propagate(False)

# ---- Lazy-Loading Screen Registry ----
# loaded_frames dict track karta hai ki kaunse screens already initialize ho chuke hain.
# Pehli baar visit karne par class instantiate hoti hai, doosri baar sirf frame raise hota hai.
global loaded_frames
loaded_frames = {}


def change_color(b, frame, frame_name):
    """
    Sidebar navigation ka main controller function.

    Kaam:
    1. Saare sidebar buttons transparent karta hai, clicked button highlight karta hai.
    2. Agar screen pehli baar visit ho raha hai to uska class instantiate karta hai (lazy loading).
    3. Agar screen ka need_update flag True ho to refresh_data() call karta hai.
    4. Agar add_expense screen pe jao aur naya category add hua ho to
       change_categories() se dropdown refresh karta hai.
    5. clicked frame ko tkraise() se upar lata hai (visible karta hai).
    """
    for btn in btns:
        btn.configure(fg_color='transparent')
    b.configure(fg_color='#1F6AA5')

    if frame_name not in loaded_frames:
        if frame_name == "dashboard":
            loaded_frames["dashboard"] = dashboard(dashboard_frame)
        elif frame_name == "add_expense":
            loaded_frames["add_expense"] = add_expenses_class()
        elif frame_name == "view_expense":
            loaded_frames['view_expense'] = view_expenses_class()
        elif frame_name == "report_frame":
            loaded_frames["report_frame"] = report_class()
        elif frame_name == "settings_frame":
            loaded_frames['settings_frame'] = setting_class()

    if frame_name in loaded_frames and need_update.get(frame_name):
        loaded_frames[frame_name].refresh_data()
        need_update[frame_name] = False

    if frame_name == "add_expense" and new_category_added:
        loaded_frames["add_expense"].change_categories()

    frame.tkraise()


# ---- Sidebar Buttons ----
b1 = ctk.CTkButton(menu_frame, text="Dashboard", fg_color='transparent', corner_radius=10, height=40,
                   font=("arial", 15, "normal"), command=lambda: change_color(b1, dashboard_frame, "dashboard"))
b1.pack(padx=(0, 15), pady=(30, 10), fill='x')

b2 = ctk.CTkButton(menu_frame, text="Add Expenses", fg_color='transparent', corner_radius=10, height=40,
                   font=("arial", 15, "normal"), command=lambda: change_color(b2, add_expenses, "add_expense"))
b2.pack(padx=(0, 15), pady=(0, 10), fill='x')

b3 = ctk.CTkButton(menu_frame, text="View Expenses", fg_color='transparent', corner_radius=10, height=40,
                   font=("arial", 15, "normal"), command=lambda: change_color(b3, view_expenses, "view_expense"))
b3.pack(padx=(0, 15), pady=(0, 10), fill='x')

b4 = ctk.CTkButton(menu_frame, text="Reports", fg_color='transparent', corner_radius=10, height=40,
                   font=("arial", 15, "normal"), command=lambda: change_color(b4, reports_frame, "report_frame"))
b4.pack(padx=(0, 15), pady=(0, 10), fill='x')

b5 = ctk.CTkButton(menu_frame, text="Settings", fg_color='transparent', corner_radius=10, height=40,
                   font=("arial", 15, "normal"), command=lambda: change_color(b5, settings_frame, "settings_frame"))
b5.pack(padx=(0, 15), pady=(0, 10), fill='x')

btns = [b1, b2, b3, b4, b5]

# ---- App Start: Dashboard load karo ----
change_color(b1, dashboard_frame, "dashboard")

app.mainloop()