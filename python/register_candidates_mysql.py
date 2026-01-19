import tkinter as tk
from tkinter import messagebox, ttk
from web3 import Web3
import json
import mysql.connector
from mysql.connector import Error

# Database connection
def create_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='5216',
            database='voting_system'
        )
        return connection
    except Error as e:
        messagebox.showerror("Database Error", f"Error connecting to database: {e}")
        return None

# Connect to Hardhat blockchain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
if not w3.is_connected():
    print("❌ Could not connect to blockchain.")
    exit()

print("✅ Connected to Hardhat Blockchain")

# Load contract (update with your deployed contract address)
contract_address = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
with open("Voting_abi.json") as f:
    abi = json.load(f)

contract = w3.eth.contract(address=contract_address, abi=abi)
owner_account = w3.eth.accounts[0]

class CandidateRegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Candidate Registration System")
        self.root.state('zoomed')
        self.root.configure(bg="#f0f0f0")
        
        # Title
        title = tk.Label(root, text="🗳️ Candidate Registration System", 
                        font=("Arial", 24, "bold"), bg="#f0f0f0", fg="#2c3e50")
        title.pack(pady=30)
        
        # Main frame
        main_frame = tk.Frame(root, bg="#ffffff", relief=tk.RAISED, bd=2)
        main_frame.pack(pady=20, padx=50, fill=tk.BOTH, expand=True)
        
        # Input section
        input_frame = tk.Frame(main_frame, bg="#ffffff")
        input_frame.pack(pady=30, padx=30, fill=tk.X)
        
        tk.Label(input_frame, text="Candidate Name:", font=("Arial", 16), 
                bg="#ffffff").pack(anchor="w", pady=(0, 5))
        self.name_entry = tk.Entry(input_frame, font=("Arial", 14), width=40)
        self.name_entry.pack(pady=(0, 15), fill=tk.X)
        
        tk.Label(input_frame, text="Description:", font=("Arial", 16), 
                bg="#ffffff").pack(anchor="w", pady=(0, 5))
        self.desc_entry = tk.Text(input_frame, font=("Arial", 12), height=4, width=40)
        self.desc_entry.pack(pady=(0, 20), fill=tk.X)
        
        # Buttons
        btn_frame = tk.Frame(input_frame, bg="#ffffff")
        btn_frame.pack(fill=tk.X)
        
        tk.Button(btn_frame, text="Add Candidate to Blockchain", 
                 font=("Arial", 14), bg="#27ae60", fg="white",
                 command=self.add_candidate, width=25).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_frame, text="Refresh List", 
                 font=("Arial", 14), bg="#3498db", fg="white",
                 command=self.load_candidates, width=15).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_frame, text="Start Voting System", 
                 font=("Arial", 14), bg="#e74c3c", fg="white",
                 command=self.start_voting, width=20).pack(side=tk.LEFT)
        
        # Status label
        self.status_label = tk.Label(main_frame, text="Ready", font=("Arial", 12), 
                                   bg="#ffffff", fg="#27ae60")
        self.status_label.pack(pady=10)
        
        # Candidates list
        list_frame = tk.Frame(main_frame, bg="#ffffff")
        list_frame.pack(pady=20, padx=30, fill=tk.BOTH, expand=True)
        
        tk.Label(list_frame, text="Registered Candidates:", 
                font=("Arial", 18, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 10))
        
        # Create treeview for candidates
        columns = ("ID", "Name", "Description", "Blockchain", "Votes")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Description", text="Description")
        self.tree.heading("Blockchain", text="On Blockchain")
        self.tree.heading("Votes", text="Votes")
        
        self.tree.column("ID", width=50)
        self.tree.column("Name", width=200)
        self.tree.column("Description", width=300)
        self.tree.column("Blockchain", width=100)
        self.tree.column("Votes", width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Load initial data
        self.load_candidates()
    
    def add_candidate(self):
        name = self.name_entry.get().strip()
        description = self.desc_entry.get("1.0", tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Please enter candidate name!")
            return
        
        try:
            # Add to MySQL database first
            connection = create_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT INTO candidates (name, description) VALUES (%s, %s)",
                    (name, description)
                )
                connection.commit()
                candidate_id = cursor.lastrowid
                
                # Add to blockchain
                tx = contract.functions.addCandidate(name).transact({'from': owner_account})
                receipt = w3.eth.wait_for_transaction_receipt(tx)
                
                self.status_label.config(text=f"✅ Candidate '{name}' added successfully!", fg="#27ae60")
                self.name_entry.delete(0, tk.END)
                self.desc_entry.delete("1.0", tk.END)
                self.load_candidates()
                
                connection.close()
            
        except mysql.connector.Error as e:
            if "Duplicate entry" in str(e):
                messagebox.showerror("Error", "Candidate already exists!")
            else:
                messagebox.showerror("Database Error", f"Error: {e}")
        except Exception as e:
            messagebox.showerror("Blockchain Error", f"Error adding to blockchain: {e}")
    
    def load_candidates(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            # Load from MySQL
            connection = create_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute("SELECT id, name, description FROM candidates")
                db_candidates = cursor.fetchall()
                
                # Get blockchain candidates
                try:
                    blockchain_count = contract.functions.candidatesCount().call()
                    blockchain_candidates = []
                    for i in range(blockchain_count):
                        name, votes = contract.functions.getCandidate(i).call()
                        blockchain_candidates.append((name, votes))
                except:
                    blockchain_candidates = []
                
                # Populate treeview
                for db_candidate in db_candidates:
                    db_id, db_name, db_desc = db_candidate
                    
                    # Check if exists on blockchain
                    on_blockchain = "No"
                    votes = 0
                    for bc_name, bc_votes in blockchain_candidates:
                        if bc_name == db_name:
                            on_blockchain = "Yes"
                            votes = bc_votes
                            break
                    
                    self.tree.insert("", tk.END, values=(
                        db_id, db_name, db_desc or "N/A", on_blockchain, votes
                    ))
                
                connection.close()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error loading candidates: {e}")
    
    def start_voting(self):
        try:
            import subprocess
            subprocess.Popen(["python", "voting_system_mysql.py"])
            self.status_label.config(text="✅ Voting system started!", fg="#27ae60")
        except Exception as e:
            messagebox.showerror("Error", f"Error starting voting system: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CandidateRegistrationApp(root)
    root.mainloop()
