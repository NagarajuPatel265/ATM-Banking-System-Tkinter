# ==========================================
#          ATM PROJECT IN PYTHON
# ==========================================
#TAKING MULTIPLE USERS
from datetime import datetime
# Importing getpass module
# Used to hide password/PIN while typing
import mysql.connector
import getpass
from tkinter import *
from tkinter import messagebox
current_session_transactions = []
attempts = 3
db = mysql.connector.connect(
    host = "localhost",
    database = "atm_System",
    user = "root",
    password = "2605"
)
cursor = db.cursor(buffered=True)
print("database is connected")


def check_balance(user_id):
    query = """
            select balance
            from users
            where user_id=%s
            """
    cursor.execute(query,(user_id,))
    result = cursor.fetchone()
    balance = result[0]
    messagebox.showinfo(
        "Balance",
        f"Your Current Balance is ₹{balance}"
    )

    print("Balance Checked")
#============================
# FUNCTION TO DEPOSIT MONEY
#============================
def deposit_money(user_id):
    deposit_window = Toplevel()
    deposit_window.title("Deposit Amount")
    deposit_window.geometry("500x500")
    deposit_window.configure(bg="#0f172a")
    Label(
    deposit_window,
    text="Deposit Money",
    font=("Arial",22,"bold"),
    fg="white",
    bg="#0f172a"
    ).place(x=150, y=50)
    Label(deposit_window,text="Enter Amount to Deposit",font=("Arial",14,"bold"),fg="white",
    bg="#0f172a").place(x=40, y=150)
    amount_entry = Entry(deposit_window, width=15, font=("Arial",16))
    amount_entry.place(x=280, y=150)
    amount_entry.focus()
    # ==========================================
    # INNER DEPOSIT FUNCTION
    # ========================================== 
    def deposit():
        if amount_entry.get() == "":
            messagebox.showerror("Error","Please Enter Amount.")
            return
        amount = float(amount_entry.get())
        query = """
        UPDATE users
        SET balance = balance + %s
        WHERE user_id = %s
        """
        # EXECUTING QUERY
        cursor.execute(query,(amount,user_id))
        # SAVING CHANGES
        db.commit()
        # CURRENT TIME
        time = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        current_session_transactions.append(
    f"""
━━━━━━━━━━━━━━━━━━━━
{time}
Transaction : Deposit
Amount      : ₹{amount}
Status      : Success
━━━━━━━━━━━━━━━━━━━━
"""
)
        messagebox.showinfo(
        "Processing",
        "Transaction Processing..."
    )
        
        messagebox.showinfo("Sucess",
                            f"{time} → ₹{amount} Amount Deposited Successfully")
        
        show_receipt(user_id, "Deposit", amount)
        # ==========================================
        # INSERTING DEPOSIT TRANSACTION
        # ==========================================
        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s, %s, %s, %s)
        """


        # ==========================================
        # EXECUTING QUERY
        # ==========================================
        cursor.execute(

            transaction_query,

            (
                user_id,
                "Deposit",
                amount,
                time
            )

        )
        # ==========================================
        # SAVING TRANSACTION
        # ==========================================
        db.commit()
        amount_entry.delete(0, END)
        deposit_window.destroy()
    # ENTER KEY BIND
    amount_entry.bind(
        "<Return>",
        lambda event: deposit()
    )
    deposit_window.bind("<Escape>",lambda event: deposit_window.destroy())
    # DEPOSIT BUTTON
    Button(deposit_window,text="Deposit",command=deposit,bg="#0984e3",width=15,
fg="white",
activebackground="#74b9ff",
activeforeground="black",cursor="hand2",bd=3).place(x=230, y=250)

#============================
# FUNCTION TO WITHDRAW MONEY
#============================

def withdraw_money(user_id):
    withdraw_window = Toplevel()
    withdraw_window.title("Withdraw Amount")
    withdraw_window.geometry("500x500")
    withdraw_window.config(bg="#0f172a")
    Label(withdraw_window,text="Withdraw Amount",font=("Arial",22,"bold"),fg="white",bg="#0f172a").place(x=130, y=50)
    Label(withdraw_window,text="Enter Amount To Withdraw",font=("Arial",14,"bold"),fg="white",bg="#0f172a").place(x=40, y=150)
    amount_entry = Entry(withdraw_window,width=15,font=("Arial",16))
    amount_entry.place(x=300,y=150)
    amount_entry.focus()
   
    #*******INNER WITHDRAW FUNCTION*******
    def withdraw():
        # Getting amount from entry box
        if amount_entry.get() == "":
            messagebox.showerror("Error","Please Enter Amount")
            return
         # GETTING AMOUNT
        amount = float(amount_entry.get())
         # GETTING CURRENT BALANCE
        balance_query = """select balance 
        from users 
        where user_id=%s"""
        cursor.execute(balance_query,(user_id,))
        result = cursor.fetchone()
        balance = float(result[0])
         # Checking sufficient balance
        if amount > balance:
            messagebox.showerror(
            "Error",
            "Insufficient Balance")
            return
        # MYSQL UPDATE QUERY
        query = """update users
        set balance = balance - %s
        where user_id=%s"""
        # EXECUTING QUERY
        cursor.execute(query, (amount,user_id))    
        db.commit()
        time = datetime.now().strftime("%d-%m-%Y %I:%M %p")
        current_session_transactions.append(    f"""
 ━━━━━━━━━━━━━━━━━━━━
{time}
Transaction : Withdraw
Amount      : ₹{amount}
Status      : Success
━━━━━━━━━━━━━━━━━━━━
""")
        messagebox.showinfo(
    "Processing",
    "Transaction Processing..."
)
        messagebox.showinfo("Sucess",
                                f"{time} → ₹{amount} Withdrawn Successfully")
        show_receipt(user_id, "Withdraw", amount)
            # ==========================================
        # INSERT TRANSACTION INTO DATABASE
        # ==========================================
        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s, %s, %s, %s)
        """


            # ==========================================
            # EXECUTING QUERY
            # ==========================================
        cursor.execute(transaction_query,(user_id,"Withdraw",amount,time))


    # ==========================================
    # SAVING TRANSACTION
    # ==========================================
        db.commit()
        amount_entry.delete(0, END)
        withdraw_window.destroy()
    amount_entry.bind(
    "<Return>",
    lambda event: withdraw()
)
    withdraw_window.bind("<Escape>",lambda event: withdraw_window.destroy())

    Button(withdraw_window,text="Withdraw",command=withdraw,font=("Arial",14,"bold"),width=15,bg="#d63031",
fg="white",
activebackground="#ff7675",
activeforeground="black",
bd=3,cursor="hand2"
).place(x=190, y=250)

# ==========================================
# FUNCTION TO MINI STATEMENT
# ==========================================
def mini_statement(user_id):
    # ==========================================
    # CREATING WINDOW
    # ==========================================
    statement_window = Toplevel()
    statement_window.title("MINI STATEMENT")
    statement_window.geometry("500x500")
    statement_window.config(bg="#0f172a")
    statement_window.focus_force()
    # ==========================================
    # SCROLLBAR
    # ==========================================
    scrollbar = Scrollbar(statement_window)
    scrollbar.place(x=430, y=130, height=250)
    # ==========================================
    # HEADING LABEL
    # ==========================================
    Label(

        statement_window,

        text="MINI STATEMENT",

        font=("Arial",22,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=120, y=40)


    # ==========================================
    # TEXT BOX
    # ==========================================
    text_box = Text(

        statement_window,

        width=40,

        height=15,

        font=("Arial",12),

        bg="#fff9c4",

        fg="black",

        yscrollcommand=scrollbar.set

    )

    text_box.place(x=70, y=120)


    # ==========================================
    # CONNECTING SCROLLBAR
    # ==========================================
    scrollbar.config(command=text_box.yview)


    # ==========================================
    # GETTING AVAILABLE BALANCE
    # ==========================================
    balance_query = """
    SELECT balance
    FROM users
    WHERE user_id=%s
    """

    cursor.execute(balance_query, (user_id,))

    result = cursor.fetchone()

    available_balance = result[0]


    # ==========================================
    # AVAILABLE BALANCE LABEL
    # ==========================================
    Label(

        statement_window,

        text=f"Available Balance : ₹{available_balance}",

        font=("Arial",14,"bold"),

        fg="#55efc4",

        bg="#0f172a"

    ).place(x=110, y=90)


    # ==========================================
    # CHECKING SESSION TRANSACTIONS
    # ==========================================
    if len(current_session_transactions) == 0:

        text_box.insert(
            END,
            "No Transactions Available"
        )

    else:
        recent_transactions = current_session_transactions[-5:]

        for transaction in recent_transactions:

            text_box.insert(
                END,
                transaction + "\n\n"
            )
    statement_window.bind("<Escape>",lambda event: statement_window.destroy())


    # ==========================================
    # DISABLING TEXT EDITING
    # ==========================================
    text_box.config(state=DISABLED)
# ==========================================
# FUNCTION TO TRANSFER MONEY
# ==========================================
def transfer_money(user_id):
    transfer_window = Toplevel()
    transfer_window.title("Transfer Money")
    transfer_window.geometry("500x500") 
    transfer_window.config(bg="#0f172a")
    Label(transfer_window,text="Transfer Money",font=("Arial",22,"bold"),bg="#0f172a",fg="white").place(x=120,y=40)
    Label(transfer_window,text="Receiver User ID",font=("Arial",14,"bold"),bg="#0f172a",fg="white").place(x=40,y=150)
    receiver_entry = Entry(transfer_window,font=("Arial",16),width=18)
    receiver_entry.place(x=260,y=150)
    receiver_entry.focus()
    receiver_entry.bind(
    "<Return>",
    lambda event: amount_entry.focus())
    Label(transfer_window,text="Transfer Amount",font=("Arial",14,"bold"),bg="#0f172a",fg="white").place(x=40,y=200)
    amount_entry = Entry(transfer_window,width=18,font=("Arial",16))
    amount_entry.place(x=260, y=200)
    amount_entry.bind(
    "<Return>",
    lambda event: transfer())
    # ==========================================
    # INNER TRANSFER FUNCTION
    # ==========================================
    def transfer():
        if receiver_entry.get() == "" or amount_entry.get() == "":
            messagebox.showerror("Error","Please Fill All Fields")
            return
        # Getting receiver ID
        receiver_id = receiver_entry.get()
        # Getting amount
        amount = float(amount_entry.get())
        # Checking receiver exists
        query = """select * from users where user_id=%s"""
        cursor.execute(query,(receiver_id,))
        result = cursor.fetchone()
        if not result:
            messagebox.showerror("Error",
                                "Receiver User ID Not Found"
                                )
            return
        # Preventing self transfer
        if receiver_id == user_id:
            messagebox.showerror("Error",
                                "Cannot Transfer To Same Account"
                                )
            return
        # GETTING SENDER BALANCE
        balance_query = """select balance 
        from users
        where user_id=%s"""
        cursor.execute(balance_query,(user_id,))
        result = cursor.fetchone()
        balance = float(result[0])
         # CHECKING SUFFICIENT BALANCE
        if amount > balance:
            messagebox.showerror("Error",
                                "Insufficient Balance")
            return
            # Deducting sender balance
        sender_query="""update users
        set balance=balance-%s
        where user_id=%s"""
        cursor.execute(sender_query,(amount,user_id))
            # ADDING RECEIVER BALANCE
        receiver_query = """update users 
        set balance = balance+%s
        where user_id = %s"""
        cursor.execute(receiver_query,(amount,receiver_id))
        db.commit()
            # Storing sender transaction
        time=datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
        current_session_transactions.append(

    f"""
━━━━━━━━━━━━━━━━━━━━
{time}
Transaction : Transfer
Amount      : ₹{amount}
Status      : Success
━━━━━━━━━━━━━━━━━━━━
"""
)
            # Sender Transaction
                    # ==========================================
        # INSERT TRANSACTION INTO DATABASE
        # ==========================================
        transaction_query = """
        INSERT INTO transactions
        (user_id, transaction_type, amount, transaction_time)
        VALUES(%s, %s, %s, %s)
        """
        # ==========================================
        # EXECUTING QUERY
        # ==========================================
        cursor.execute(

            transaction_query,

            (
                user_id,
                "Transfer",
                amount,
                time
            )

        )
        # ==========================================
        # SAVING TRANSACTION
        # ==========================================
        db.commit()
        messagebox.showinfo(
    "Processing",
    "Transaction Processing...",
)
            #Seneder Success message
        messagebox.showinfo("Success",
                                f"₹{amount} Transferred Successfully")
        show_receipt(user_id, "Transfer", amount)
            # CLEARING ENTRIES
        receiver_entry.delete(0, END)
        amount_entry.delete(0, END)
        transfer_window.destroy()
     # TRANSFER BUTTON
    transfer_window.bind("<Escape>",lambda event: transfer_window.destroy())

    Button(transfer_window,text="Transfer",command=transfer,font=("Arial",14,"bold"),width=10,fg="black",bg="#fdcb6e",activebackground="#fdcb6e"
,activeforeground="black",bd=3,cursor="hand2").place(x=190,y=300)   
# ==========================================
# FUNCTION TO SHOW TRANSACTION RECEIPT
# ==========================================
def show_receipt(user_id, transaction_type, amount):

    # Creating Receipt Window
    receipt_window = Toplevel()

    receipt_window.title("Transaction Receipt")

    receipt_window.geometry("500x500")

    receipt_window.configure(bg="#0f172a")


    # ==========================================
    # GET CURRENT DATE & TIME
    # ==========================================
    time = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")


    # ==========================================
    # HEADING LABEL
    # ==========================================
    Label(

        receipt_window,

        text="ATM RECEIPT",

        font=("Arial",24,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=130, y=40)


    # ==========================================
    # TRANSACTION TYPE
    # ==========================================
    Label(

        receipt_window,

        text=f"Transaction : {transaction_type}",

        font=("Arial",14,"bold"),

        fg="#74b9ff",

        bg="#0f172a"

    ).place(x=60, y=140)


    # ==========================================
    # AMOUNT
    # ==========================================
    Label(

        receipt_window,

        text=f"Amount : ₹{amount}",

        font=("Arial",14,"bold"),

        fg="#55efc4",

        bg="#0f172a"

    ).place(x=60, y=200)
    # GETTING AVAILABLE BALANCE
    balance_query = """
    SELECT balance
    FROM users
    WHERE user_id=%s
    """

    cursor.execute(balance_query, (user_id,))

    result = cursor.fetchone()

    available_balance = result[0]

    # ==========================================
    # AVAILABLE BALANCE
    # ==========================================
    Label(

        receipt_window,

        text=f"Available Balance : ₹{available_balance}",

        font=("Arial",14,"bold"),

        fg="#ffeaa7",

        bg="#0f172a"

    ).place(x=60, y=280)


    # ==========================================
    # DATE & TIME
    # ==========================================
    Label(

        receipt_window,

        text=f"Date & Time : {time}",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=60, y=320)


    # ==========================================
    # SUCCESS MESSAGE
    # ==========================================
    Label(

        receipt_window,

        text="Transaction Successful",

        font=("Arial",16,"bold"),

        fg="#00b894",

        bg="#0f172a"

    ).place(x=120, y=420)
    receipt_window.after(10000, receipt_window.destroy)

# ==========================================
# FUNCTION TO CHANGE PIN
# ==========================================
def change_pin(user_id):

    # Creating Change PIN Window
    pin_window = Toplevel()

    pin_window.title("Change PIN")

    pin_window.geometry("500x500")

    pin_window.configure(bg="#0f172a")
    pin_window.focus_force()

    # ==========================================
    # HEADING LABEL
    # ==========================================
    Label(

        pin_window,

        text="CHANGE PIN",

        font=("Arial",22,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=160, y=40)


    # ==========================================
    # CURRENT PIN LABEL
    # ==========================================
    Label(

        pin_window,

        text="Current PIN",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=60, y=130)


    # ==========================================
    # CURRENT PIN ENTRY
    # ==========================================
    current_pin_entry = Entry(

        pin_window,

        width=18,

        font=("Arial",16),

        show="*"

    )

    current_pin_entry.place(x=260, y=130)
    current_pin_entry.bind(
    "<Return>",
    lambda event: new_pin_entry.focus())

    # ==========================================
    # NEW PIN LABEL
    # ==========================================
    Label(

        pin_window,

        text="New PIN",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=60, y=180)


    # ==========================================
    # NEW PIN ENTRY
    # ==========================================
    new_pin_entry = Entry(

        pin_window,

        width=18,

        font=("Arial",16),

        show="*"

    )

    new_pin_entry.place(x=260, y=180)
    new_pin_entry.bind(
    "<Return>",
    lambda event: confirm_pin_entry.focus())

    # ==========================================
    # CONFIRM PIN LABEL
    # ==========================================
    Label(
        pin_window,
        text="Confirm PIN",
        font=("Arial",14,"bold"),
        fg="white",
        bg="#0f172a"
    ).place(x=60, y=230)
    # ==========================================
    # CONFIRM PIN ENTRY
    # ==========================================
    confirm_pin_entry = Entry(
        pin_window,
        width=18,
        font=("Arial",16),
        show="*"
    )
    confirm_pin_entry.place(x=260, y=230)
    confirm_pin_entry.bind(
    "<Return>",
    lambda event: update_pin())
    # ==========================================
    # INNER FUNCTION TO UPDATE PIN
    # ==========================================
    def update_pin():
        # Getting entered PINs
        current_pin = current_pin_entry.get()
        new_pin = new_pin_entry.get()
        confirm_pin = confirm_pin_entry.get()
        if len(new_pin)!=4 or not new_pin.isdigit():
            messagebox.showerror("Error","PIN Must Be 4 Digits")
            return
        # CHECKING CURRENT PIN
        query = """select pin 
        from users
        where user_id=%s"""
        cursor.execute(query,(user_id,))
        result = cursor.fetchone()
        db_pin = result[0]
        # Checking current PIN
        if current_pin != db_pin:

            messagebox.showerror(
                "Error",
                "Incorrect Current PIN"
            )
            return

        if new_pin != confirm_pin:

            messagebox.showerror(
                "Error",
                "New PIN and Confirm PIN Do Not Match"
            )
            return
        # Updating New PIN match
        update_query = """update users
        set pin=%s
        where user_id = %s"""
        cursor.execute(update_query,(new_pin,user_id))
        db.commit()

        # Success message
        messagebox.showinfo(
        "Success",
        f"PIN Changed Successfully\nYour New PIN is {new_pin}")
        pin_window.destroy()
    pin_window.bind("<Escape>",lambda event: pin_window.destroy())

    # ==========================================
    # CHANGE PIN BUTTON
    # ==========================================
    Button(
        pin_window,
        text="Change PIN",
        command=update_pin,
        font=("Arial",14,"bold"),
        width=14,
        bg="#00cec9",
        fg="black",
        activebackground="#81ecec",
        cursor="hand2",activeforeground="black"
    ).place(x=170, y=300)

# ==========================================
# FUNCTION TO REGISTER NEW USER
# ==========================================
def register_user():

    # Creating Register Window
    register_window = Toplevel()

    register_window.title("User Registration")

    register_window.geometry("500x500")

    register_window.configure(bg="#0f172a")


    # ==========================================
    # HEADING LABEL
    # ==========================================
    Label(

        register_window,

        text="CREATE ACCOUNT",

        font=("Arial",22,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=120, y=40)


    # ==========================================
    # USER ID LABEL
    # ==========================================
    Label(

        register_window,

        text="Create User ID",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=40, y=140)


    # ==========================================
    # USER ID ENTRY
    # ==========================================
    new_user_entry = Entry(

        register_window,

        width=18,

        font=("Arial",16)

    )

    new_user_entry.place(x=260, y=140)
    new_user_entry.bind(
        "<Return>",
        lambda event: new_pin_entry.focus()
    )

    # ==========================================
    # PIN LABEL
    # ==========================================
    Label(

        register_window,

        text="Create PIN",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=40, y=220)


    # ==========================================
    # PIN ENTRY
    # ==========================================
    new_pin_entry = Entry(

        register_window,

        width=18,

        font=("Arial",16),

        show="*"

    )

    new_pin_entry.place(x=260, y=220)
    new_pin_entry.bind(
        "<Return>",
        lambda event: balance_entry.focus()
    )

    # ==========================================
    # BALANCE LABEL
    # ==========================================
    Label(

        register_window,

        text="Initial Balance",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#0f172a"

    ).place(x=40, y=300)


    # ==========================================
    # BALANCE ENTRY
    # ==========================================
    balance_entry = Entry(

        register_window,

        width=18,

        font=("Arial",16)

    )

    balance_entry.place(x=260, y=300)
    balance_entry.bind(
    "<Return>",
    lambda event: create_account())

    # ==========================================
    # INNER FUNCTION TO CREATE ACCOUNT
    # ==========================================
    def create_account():

        # Getting entered values
        new_user = new_user_entry.get()

        new_pin = new_pin_entry.get()
        if len(new_pin)!=4 or not new_pin.isdigit():
            messagebox.showerror("Error",
                                 "PIN Must Be in 4 Digits")
            return

        balance = float(balance_entry.get())

        # EMPTY FIELD CHECK
        if new_user=="" or new_pin=="" or balance=="":
            messagebox.showerror("Error","Please Fill All Fields")
            return

        # CHECKING EXISTING USER
        check_query = """select * from users
        where user_id = %s"""
        cursor.execute(check_query,(new_user,))
        result = cursor.fetchone()


        if result:

            messagebox.showerror(
                "Error",
                "User ID Already Exists"
            )
            return
        
        #INSERT QUERY
        insert_query = """Insert into users(user_id,pin,balance)
        values(%s,%s,%s)"""
        cursor.execute(insert_query,(new_user,new_pin,float(balance)))
        db.commit()


        # Success message
        messagebox.showinfo(
            "Success",
            f"Account Created Successfully\nUser ID : {new_user}"
            )

    register_window.bind("<Escape>",lambda event: register_window.destroy())

    # ==========================================
    # CREATE ACCOUNT BUTTON
    # ==========================================
    Button(register_window,
        text="Create Account",
        command=create_account,
        font=("Arial",14,"bold"),
        width=15,
        bg="#00b894",
        fg="white",
        activebackground="#55efc4",
        activeforeground="black", bd=3,
    relief=RAISED,cursor="hand2").place(x=150, y=390)
    # CLEARING ENTRY BOXES
    new_user_entry.delete(0, END)

    new_pin_entry.delete(0, END)

    balance_entry.delete(0, END)
    
    
# ==========================================
# FUNCTION TO LOGOUT
# ==========================================
def logout(dashboard_window):
    confirm = messagebox.askyesno(

    "Confirm Logout",

    "Are You Sure You Want To Logout?"

)
    if confirm == False:
        return
    current_session_transactions.clear()

    # Closing Dashboard Window
    dashboard_window.destroy()


    # Clearing User ID Entry Box
    user_entry.delete(0, END)


    # Clearing PIN Entry Box
    Pin_entry.delete(0, END)

    window.deiconify()
    # Success Message
    messagebox.showinfo(
        "Logout",
        "Logged Out Successfully"
    )
def exit_app(dashboard_window):

    messagebox.showinfo(
        "Exit",
        "Thank You For Using ATM"
    )

    dashboard_window.destroy()
#============================
# FUNCTION TO LOGIN
#============================
def login():
    global attempts
    # Getting User ID from entry box
    user_id = user_entry.get()
    # Getting PIN from entry box
    Pin = Pin_entry.get()
    if attempts == 0:
        messagebox.showerror("Blocked",
                            "Too Many Wrong Attempts\nAccount Temporarily Locked")
        return
    if len(Pin)!=4 or not Pin.isdigit():
            messagebox.showerror("Error","PIN Must Be 4 Digits")
            return
    # ==========================================
    # MYSQL LOGIN QUERY
    # ==========================================
    query = "select * from users where user_id=%s AND Pin=%s"
    cursor.execute(query,(user_id, Pin))
    result = cursor.fetchone()   
    
    # ==========================================
    # CHECKING LOGIN
    # ==========================================    
    if result:
        attempts = 3
        messagebox.showinfo("Login Success","Login Successfully")
        window.withdraw()
        # Opening Dashboard
        dashboard(user_id)
    else: 
        attempts-=1
        messagebox.showerror(
           "Error",
            f"Invalid User ID or PIN\nRemaining Attempts : {attempts}"
            )
  

def dashboard(user_id):
    dashboard_window = Toplevel()
    Label(dashboard_window,text=f"Welcome User {user_id}",font=("Arial",14,"bold"),fg="#74b9ff",bg="#0f172a").place(x=170, y=90)

    dashboard_window.title("ATM Dashboard")
    dashboard_window.geometry("500x500")
    dashboard_window.configure(bg="#0f172a")
    # ==========================================
# ATM CARD FRAME
# ==========================================
    card_frame = Frame(
        dashboard_window,
        bg="#1e293b",
        width=380,
        height=120,
        bd=4,
        relief=RIDGE
    )
    card_frame.place(x=62, y=20)


    # ==========================================
    # BANK NAME
    # ==========================================
    Label(
        card_frame,
        text="STATE BANK OF INDIA",
        font=("Arial",18,"bold"),
        fg="#00cec9",
        bg="#1e293b"
    ).place(x=75, y=10)


    # ==========================================
    # USER ID
    # ==========================================
    Label(

        card_frame,

        text=f"USER ID : {user_id}",

        font=("Arial",14,"bold"),

        fg="white",

        bg="#1e293b"

    ).place(x=30, y=55)


    # ==========================================
    # WELCOME MESSAGE
    # ==========================================
    Label(

        card_frame,

        text="WELCOME BACK",

        font=("Arial",12,"bold"),

        fg="#74b9ff",

        bg="#1e293b"

    ).place(x=220, y=58)
    #Balance enquire Button
    Button(
    dashboard_window,
    text="Balance Enquire",
    command=lambda: check_balance(user_id),
    font=("Arial",14,"bold"),
    width=15,
    bg="#00b894",
    fg="white",
    activebackground="#55efc4",
activeforeground="black", bd=3,

    relief=RAISED,cursor="hand2").place(x=50, y=160)

    #Deposit Button
    Button(dashboard_window,text="Deposite", font=("Arial",14,"bold"),
    width=15,
    bg="#0984e3",
    fg="white",
    activebackground="#74b9ff",
    activeforeground="black", bd=3,

    relief=RAISED,cursor="hand2"
    ,command=lambda : deposit_money(user_id)).place(x=50, y=220)
    
    #Withdraw Button
    Button(dashboard_window,text="Withdraw", font=("Arial",14,"bold"),
    width=15,
    bg="#d63031",
    fg="white",
    activebackground="#ff7675",
    activeforeground="black", bd=3,

    relief=RAISED,cursor="hand2",
    command=lambda : withdraw_money(user_id)).place(x=50, y=280)
    
    #Mini Statement Button

    Button(dashboard_window,text="Mini Statement",
           font=("Arial",14,"bold"),bg="#6c5ce7",
           fg="white",activebackground="#a29bfe",
           activeforeground="black",cursor="hand2",
           bd=3,relief=RAISED,width=15,
           command=lambda : mini_statement(user_id)).place(x=50,y=340)
    
    #Transfer Button
    Button(
    dashboard_window,
    text="Transfer Money",
    font=("Arial",14,"bold"),
    width=15,
    command=lambda: transfer_money(user_id),
    bg="#f39c12",
    fg="black",
    activebackground="#fdcb6e",
    activeforeground="black", bd=3,

    relief=RAISED,cursor="hand2"
    ).place(x=270, y=160)

    #PIN CHANGE BUTTON
    Button(
    dashboard_window,
    text="Change PIN",
    font=("Arial",14,"bold"),
    width=15,
    command=lambda : change_pin(user_id),
    bg="#00cec9",
    fg="black",
    activebackground="#81ecec",
    activeforeground="black", bd=3,

    relief=RAISED,cursor="hand2"
    ).place(x=270, y=220)

    #EXIT BUTTON
    Button(dashboard_window,text="Exit",
    command=lambda:exit_app(dashboard_window),
    font=("Arial",14,"bold"),
    width=15,
    bg="#2d3436",
    fg="white",
    activebackground="#636e72",
    activeforeground="white", bd=3,

    relief=RAISED,cursor="hand2").place(x=270, y=280)
    #BUTTON TO LOGOUT
    Button(
    dashboard_window,
    text="Logout",
    command=lambda: logout(dashboard_window),
    font=("Arial",14,"bold"),
    width=12,
    bg="#d63031",
    fg="white",
    activebackground="#636e72",
activeforeground="white", bd=3,

    relief=RAISED,cursor="hand2"

).place(x=170, y=430)
# MOVE TO PIN WHEN ENTER PRESSED

window = Tk()
window.title("ATM SYSTEM")
window.geometry("500x500")
window.configure(bg="#0f172a")
Label(window, text="ATM SYSTEM",bg="#0f172a",fg="white", font=("Arial",24,"bold")).place(x=140, y=30)
Label(

    window,

    text="Enter User ID",

    font=("Arial", 14, "bold"),

    fg="white",

    bg="#0f172a"

).place(x=60, y=170)
user_entry = Entry(window, width=20, font=("Arial",16))

user_entry.place(x=230, y=170)
user_entry.focus()
Label(

    window,

    text="Enter PIN",

    font=("Arial", 14, "bold"),

    fg="white",

    bg="#0f172a"

).place(x=60, y=240)

Pin_entry=Entry(window,text="PIN",width=20,font=("Arial",16))
Pin_entry.place(x=230, y=240)
user_entry.bind(
    "<Return>",
    lambda event: Pin_entry.focus()
)

# LOGIN WHEN ENTER PRESSED IN PIN FIELD
Pin_entry.bind(
    "<Return>",
    lambda event: login()
)
current_session_transactions.clear()
login_button = Button(window, text="Login",command=login,font=("Arial",16,"bold"),width=10)
login_button.place(x=180, y=300)
Button(window, text="Check Balance", command=check_balance,bg="#0984e3",
fg="white",
activebackground="#74b9ff",
activeforeground="black")
Button(

    window,

    text="Register",

    command=register_user,

    font=("Arial",14,"bold"),

    width=11,

    bg="#0984e3",

    fg="white"

).place(x=180, y=350)


window.mainloop()

