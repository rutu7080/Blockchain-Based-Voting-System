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
accounts = w3.eth.accounts


class VotingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Blockchain Voting System")
        
        # FIXED: Proper responsive window sizing
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Use 85% of screen size (leaves room for taskbar)
        width = int(screen_width * 0.85)
        height = int(screen_height * 0.85)
        
        # Center window on screen
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # Set proper geometry with minimum size
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(900, 600)  # Prevent too small
        self.root.configure(bg="#1a1a2e")
        
        self.current_voter = None
        self.selected_candidate = tk.IntVar(value=-1)
        
        self.setup_ui()
        self.load_candidates()
        
        print("✅ Responsive voting system initialized")
        print(f"📐 Window size: {width}x{height}")
        print("🔧 Buttons should be visible at bottom!")
    
    def setup_ui(self):
        # Compact title
        title = tk.Label(self.root, text="🗳️ Blockchain Voting System", 
                        font=("Arial", 20, "bold"), fg="#eee", bg="#1a1a2e")
        title.pack(pady=10)
        
        # Main container with proper proportions
        main_frame = tk.Frame(self.root, bg="#16213e", relief=tk.RAISED, bd=2)
        main_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # TOP: Compact voter verification
        voter_frame = tk.LabelFrame(main_frame, text="Voter Verification", 
                                   font=("Arial", 12, "bold"), fg="#eee", bg="#16213e")
        voter_frame.pack(pady=10, padx=10, fill=tk.X)
        
        # Horizontal layout for voter controls
        voter_controls = tk.Frame(voter_frame, bg="#16213e")
        voter_controls.pack(pady=10, fill=tk.X)
        
        tk.Label(voter_controls, text="Voter ID:", font=("Arial", 12), 
                fg="#eee", bg="#16213e").pack(side=tk.LEFT, padx=10)
        
        self.voter_id_entry = tk.Entry(voter_controls, font=("Arial", 12), width=15)
        self.voter_id_entry.pack(side=tk.LEFT, padx=10)
        
        tk.Button(voter_controls, text="Verify", font=("Arial", 10), 
                 bg="#27ae60", fg="white", command=self.verify_voter).pack(side=tk.LEFT, padx=10)
        
        self.voter_status_label = tk.Label(voter_frame, text="Please enter your Voter ID", 
                                          font=("Arial", 11), fg="#f39c12", bg="#16213e")
        self.voter_status_label.pack(pady=5)
        
        # MIDDLE: Voting section (most space)
        self.voting_frame = tk.LabelFrame(main_frame, text="Cast Your Vote", 
                                         font=("Arial", 12, "bold"), fg="#eee", bg="#16213e")
        self.voting_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        # Candidates with scrollbar (compact)
        candidates_container = tk.Frame(self.voting_frame, bg="#16213e")
        candidates_container.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Scrollable candidates list with limited height
        canvas = tk.Canvas(candidates_container, bg="#16213e", highlightthickness=0, height=300)
        scrollbar = tk.Scrollbar(candidates_container, orient="vertical", command=canvas.yview)
        self.candidates_frame = tk.Frame(canvas, bg="#16213e")
        
        self.candidates_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.candidates_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # BOTTOM: Fixed buttons area - GUARANTEED VISIBILITY
        self.create_button_area()
    
    def create_button_area(self):
        """Create fixed button area at bottom - GUARANTEED VISIBLE"""
        # Create fixed button area at bottom (outside main content)
        button_container = tk.Frame(self.root, bg="#2c3e50", height=80)
        button_container.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        button_container.pack_propagate(False)  # Keep fixed height
        
        # Center buttons
        btn_frame = tk.Frame(button_container, bg="#2c3e50")
        btn_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Create visible buttons with high contrast
        self.submit_btn = tk.Button(btn_frame, text="SUBMIT VOTE", 
                                   font=("Arial", 12, "bold"), bg="#e74c3c", fg="white",
                                   command=self.submit_vote, width=12, height=2,
                                   relief=tk.RAISED, bd=3, cursor="hand2")
        self.submit_btn.pack(side=tk.LEFT, padx=10)
        
        self.results_btn = tk.Button(btn_frame, text="SHOW RESULTS", 
                                    font=("Arial", 12, "bold"), bg="#3498db", fg="white",
                                    command=self.show_results, width=12, height=2,
                                    relief=tk.RAISED, bd=3, cursor="hand2")
        self.results_btn.pack(side=tk.LEFT, padx=10)
        
        self.refresh_btn = tk.Button(btn_frame, text="REFRESH", 
                                    font=("Arial", 12, "bold"), bg="#95a5a6", fg="white",
                                    command=self.load_candidates, width=12, height=2,
                                    relief=tk.RAISED, bd=3, cursor="hand2")
        self.refresh_btn.pack(side=tk.LEFT, padx=10)
        
        # Update button states
        self.update_button_states()
        
        print("✅ Buttons created at bottom of window")
    
    def update_button_states(self):
        """Update button states based on voter verification"""
        enabled = self.current_voter is not None
        state = "normal" if enabled else "disabled"
        
        # Update buttons
        if hasattr(self, 'submit_btn'):
            self.submit_btn.config(state=state)
        if hasattr(self, 'results_btn'):
            self.results_btn.config(state="normal")  # Always enabled
        if hasattr(self, 'refresh_btn'):
            self.refresh_btn.config(state="normal")  # Always enabled
    
    def toggle_voting_frame(self, enabled):
        """Only disable radio buttons, not main buttons"""
        state = "normal" if enabled else "disabled"
        for widget in self.candidates_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                for subwidget in widget.winfo_children():
                    if isinstance(subwidget, tk.Radiobutton):
                        subwidget.config(state=state)
        
        # Update button states
        self.root.after(100, self.update_button_states)
    
    def verify_voter(self):
        """ENHANCED voter verification with debug info and duplicate vote fix"""
        voter_id = self.voter_id_entry.get().strip()
        if not voter_id:
            messagebox.showerror("Error", "Please enter Voter ID!")
            return
        
        try:
            connection = create_connection()
            if connection:
                cursor = connection.cursor()
                
                # DEBUG: Check if voter exists
                cursor.execute("SELECT voter_id, name, is_active FROM voters WHERE voter_id = %s", (voter_id,))
                voter = cursor.fetchone()
                print(f"🔍 DEBUG: Looking for voter '{voter_id}', found: {voter}")
                
                if not voter:
                    self.voter_status_label.config(
                        text="❌ Voter ID not found!", fg="#e74c3c"
                    )
                    self.toggle_voting_frame(False)
                    return
                
                voter_id_db, name, is_active = voter
                
                if not is_active:
                    self.voter_status_label.config(
                        text="❌ Voter ID is inactive!", fg="#e74c3c"
                    )
                    self.toggle_voting_frame(False)
                    return
                
                # DEBUG: Check if already voted - ENHANCED WITH DETAILS
                cursor.execute("SELECT COUNT(*) FROM blockchain_votes WHERE voter_id = %s", (voter_id_db,))
                vote_count = cursor.fetchone()[0]
                print(f"🔍 DEBUG: Voter '{voter_id_db}' has {vote_count} votes in database")
                
                if vote_count > 0:
                    # Show which candidate they voted for and when
                    cursor.execute("""
                        SELECT c.name, bv.voted_at, bv.transaction_hash
                        FROM blockchain_votes bv 
                        JOIN candidates c ON bv.candidate_id = c.id 
                        WHERE bv.voter_id = %s 
                        ORDER BY bv.voted_at DESC LIMIT 1
                    """, (voter_id_db,))
                    vote_info = cursor.fetchone()
                    
                    if vote_info:
                        candidate_name, voted_at, tx_hash = vote_info
                        self.voter_status_label.config(
                            text=f"❌ Already voted for {candidate_name} at {voted_at.strftime('%H:%M:%S')}", 
                            fg="#e74c3c"
                        )
                        print(f"🔍 DEBUG: Vote details - Candidate: {candidate_name}, Time: {voted_at}, TX: {tx_hash[:20]}...")
                    else:
                        self.voter_status_label.config(text="❌ You have already voted!", fg="#e74c3c")
                    
                    self.toggle_voting_frame(False)
                    return
                
                # Voter verified successfully
                self.current_voter = {
                    'voter_id': voter_id_db,
                    'name': name
                }
                
                self.voter_status_label.config(
                    text=f"✅ Welcome, {name}! You can now vote.", fg="#27ae60"
                )
                self.toggle_voting_frame(True)
                connection.close()
                print(f"✅ DEBUG: Voter {voter_id_db} ({name}) verified successfully")
                
        except Exception as e:
            print(f"❌ DEBUG: Database error during verification: {e}")
            messagebox.showerror("Error", f"Error verifying voter: {e}")
            self.toggle_voting_frame(False)
    
    def load_candidates(self):
        # Clear existing candidates
        for widget in self.candidates_frame.winfo_children():
            widget.destroy()
        
        try:
            connection = create_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute("SELECT id, name, description FROM candidates")
                candidates = cursor.fetchall()
                
                if not candidates:
                    tk.Label(self.candidates_frame, text="No candidates found", 
                            font=("Arial", 16), fg="#e74c3c", bg="#16213e").pack(pady=20)
                    return
                
                # Get blockchain candidate count
                try:
                    blockchain_count = contract.functions.candidatesCount().call()
                    print(f"🔍 DEBUG: Database candidates: {len(candidates)}, Blockchain candidates: {blockchain_count}")
                    
                    if blockchain_count == 0:
                        tk.Label(self.candidates_frame, 
                                text="⚠️ No candidates registered on blockchain!\nPlease add candidates first.", 
                                font=("Arial", 14), fg="#e74c3c", bg="#16213e").pack(pady=20)
                        return
                    
                    display_count = min(len(candidates), blockchain_count)
                    
                except Exception as e:
                    print(f"❌ DEBUG: Blockchain error: {e}")
                    display_count = len(candidates)
                
                # Create candidate radio buttons with compact design
                for i in range(display_count):
                    candidate_id, name, description = candidates[i]
                    
                    # Get vote count from blockchain
                    try:
                        bc_name, votes = contract.functions.getCandidate(i).call()
                    except:
                        votes = 0
                    
                    candidate_frame = tk.Frame(self.candidates_frame, bg="#0f3460", relief=tk.RAISED, bd=2)
                    candidate_frame.pack(pady=5, padx=20, fill=tk.X)
                    
                    radio = tk.Radiobutton(
                        candidate_frame, 
                        text=f"{name} ({votes} votes)",
                        variable=self.selected_candidate, 
                        value=i,
                        font=("Arial", 14, "bold"),
                        fg="#eee", 
                        bg="#0f3460",
                        selectcolor="#1e88e5",
                        activebackground="#0f3460"
                    )
                    radio.pack(anchor="w", pady=3, padx=10)
                    
                    if description:
                        desc_label = tk.Label(
                            candidate_frame, 
                            text=description,
                            font=("Arial", 10),
                            fg="#bdc3c7", 
                            bg="#0f3460",
                            wraplength=500
                        )
                        desc_label.pack(anchor="w", padx=25, pady=(0, 3))
                
                connection.close()
                
        except Exception as e:
            print(f"❌ DEBUG: Error loading candidates: {e}")
            messagebox.showerror("Error", f"Error loading candidates: {e}")
    
    def submit_vote(self):
        """ENHANCED vote submission with unique blockchain accounts per voter"""
        if not self.current_voter:
            messagebox.showerror("Error", "Please verify your voter ID first!")
            return
        
        selected_idx = self.selected_candidate.get()
        if selected_idx == -1:
            messagebox.showerror("Error", "Please select a candidate!")
            return
        
        try:
            # Debug blockchain state
            blockchain_count = contract.functions.candidatesCount().call()
            voter_id = self.current_voter['voter_id']
            
            print(f"🔍 DEBUG: Submitting vote...")
            print(f"   Voter: {voter_id}")
            print(f"   Selected candidate index: {selected_idx}")
            print(f"   Blockchain candidates: {blockchain_count}")
            
            if blockchain_count == 0:
                messagebox.showerror("Error", "No candidates on blockchain! Please register candidates first.")
                return
                
            if selected_idx >= blockchain_count:
                messagebox.showerror("Error", f"Invalid selection! Selected {selected_idx} but only {blockchain_count} candidates exist.")
                return
            
            # Get candidate info
            connection = create_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT id, name FROM candidates LIMIT %s, 1", (selected_idx,))
            candidate = cursor.fetchone()
            
            if not candidate:
                messagebox.showerror("Error", "Invalid candidate selection!")
                return
            
            candidate_id, candidate_name = candidate
            
            # FIXED: Use different blockchain accounts for different voters
            voter_hash = abs(hash(voter_id)) % len(accounts)
            if voter_hash == 0:  # Avoid using accounts[0] which might be the contract owner
                voter_hash = 1
            account = accounts[min(voter_hash, len(accounts)-1)]  # Ensure we don't exceed account array
            
            print(f"🔍 DEBUG: Using blockchain account {voter_hash}: {account}")
            
            # Submit vote to blockchain
            tx = contract.functions.vote(selected_idx).transact({'from': account})
            receipt = w3.eth.wait_for_transaction_receipt(tx)
            
            print(f"✅ DEBUG: Vote transaction successful!")
            print(f"   Transaction hash: {receipt.transactionHash.hex()}")
            print(f"   Block number: {receipt.blockNumber}")
            
            # Record in database with full details
            cursor.execute(
                "INSERT INTO blockchain_votes (voter_id, candidate_id, transaction_hash, block_number) VALUES (%s, %s, %s, %s)",
                (voter_id, candidate_id, receipt.transactionHash.hex(), receipt.blockNumber)
            )
            connection.commit()
            
            # Success message with all details
            messagebox.showinfo("Success", 
                f"✅ Vote submitted successfully!\n\nVoter: {voter_id}\nCandidate: {candidate_name}\nBlockchain Account: {account}\nTransaction: {receipt.transactionHash.hex()}")
            
            # Reset everything for next voter
            self.current_voter = None
            self.voter_id_entry.delete(0, tk.END)
            self.voter_status_label.config(text="Please enter your Voter ID", fg="#f39c12")
            self.selected_candidate.set(-1)
            self.toggle_voting_frame(False)
            self.load_candidates()  # Refresh to show updated vote counts
            
            connection.close()
            print(f"✅ DEBUG: Vote complete, system reset for next voter")
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ DEBUG: Vote submission error: {error_msg}")
            
            if "Voter has already voted" in error_msg or "You have already voted" in error_msg:
                messagebox.showerror("Error", "This blockchain account has already voted!")
            elif "Invalid candidate index" in error_msg:
                messagebox.showerror("Error", "Invalid candidate selection. Please refresh and try again.")
            elif "revert" in error_msg.lower():
                messagebox.showerror("Error", f"Blockchain transaction failed: {error_msg}")
            else:
                messagebox.showerror("Error", f"Error submitting vote: {error_msg}")
    
    def show_results(self):
        """Professional results display with enhanced information"""
        try:
            results_window = tk.Toplevel(self.root)
            results_window.title("Voting Results")
            results_window.state('zoomed')
            results_window.configure(bg="#1e1e1e")
            
            # Title
            tk.Label(results_window, text="🏆 Blockchain Voting Results 🏆", 
                    font=("Arial", 28, "bold"), fg="#ffd700", bg="#1e1e1e").pack(pady=30)
            
            # Results frame
            results_frame = tk.Frame(results_window, bg="#2c3e50", relief=tk.RAISED, bd=3)
            results_frame.pack(pady=20, padx=50, fill=tk.BOTH, expand=True)
            
            # Get results from blockchain
            blockchain_count = contract.functions.candidatesCount().call()
            total_votes = 0
            results = []
            
            print(f"🔍 DEBUG: Getting results for {blockchain_count} candidates")
            
            for i in range(blockchain_count):
                name, votes = contract.functions.getCandidate(i).call()
                results.append((name, votes))
                total_votes += votes
                print(f"   {name}: {votes} votes")
            
            # Sort by votes (descending)
            results.sort(key=lambda x: x[1], reverse=True)
            
            # Display total votes and timestamp
            info_frame = tk.Frame(results_frame, bg="#2c3e50")
            info_frame.pack(pady=20)
            
            tk.Label(info_frame, text=f"Total Votes Cast: {total_votes}", 
                    font=("Arial", 18, "bold"), fg="#ecf0f1", bg="#2c3e50").pack()
            
            import datetime
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            tk.Label(info_frame, text=f"Results as of: {current_time}", 
                    font=("Arial", 12), fg="#bdc3c7", bg="#2c3e50").pack()
            
            # Display results with enhanced formatting
            for i, (name, votes) in enumerate(results):
                percentage = (votes / total_votes * 100) if total_votes > 0 else 0
                
                result_frame = tk.Frame(results_frame, bg="#34495e", relief=tk.RAISED, bd=2)
                result_frame.pack(pady=10, padx=20, fill=tk.X)
                
                # Rank colors
                rank_colors = ["#ffd700", "#c0c0c0", "#cd7f32", "#95a5a6"]
                rank_color = rank_colors[i] if i < len(rank_colors) else "#95a5a6"
                
                # Rank label
                rank_label = tk.Label(result_frame, text=f"#{i+1}", 
                                    font=("Arial", 20, "bold"), fg=rank_color, bg="#34495e")
                rank_label.pack(side=tk.LEFT, padx=20, pady=15)
                
                # Candidate info
                info_frame = tk.Frame(result_frame, bg="#34495e")
                info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=15)
                
                tk.Label(info_frame, text=name, 
                        font=("Arial", 18, "bold"), fg="#ecf0f1", bg="#34495e").pack(anchor="w")
                
                vote_text = f"{votes} votes ({percentage:.1f}%)"
                if i == 0 and votes > 0:
                    vote_text += " 🏆 WINNER"
                
                tk.Label(info_frame, text=vote_text, 
                        font=("Arial", 14), fg="#bdc3c7", bg="#34495e").pack(anchor="w")
            
            # Buttons
            button_frame = tk.Frame(results_frame, bg="#2c3e50")
            button_frame.pack(pady=20)
            
            tk.Button(button_frame, text="View Audit Trail", 
                     font=("Arial", 14), bg="#9b59b6", fg="white",
                     command=lambda: self.show_audit_trail(results_window)).pack(side=tk.LEFT, padx=10)
            
            tk.Button(button_frame, text="Refresh Results", 
                     font=("Arial", 14), bg="#27ae60", fg="white",
                     command=lambda: [results_window.destroy(), self.show_results()]).pack(side=tk.LEFT, padx=10)
            
        except Exception as e:
            print(f"❌ DEBUG: Error showing results: {e}")
            messagebox.showerror("Error", f"Error showing results: {e}")
    
    def show_audit_trail(self, parent):
        """Enhanced audit trail with complete transaction details"""
        try:
            audit_window = tk.Toplevel(parent)
            audit_window.title("Voting Audit Trail")
            audit_window.geometry("1200x800")
            audit_window.configure(bg="#2c3e50")
            
            tk.Label(audit_window, text="🔍 Complete Voting Audit Trail", 
                    font=("Arial", 20, "bold"), fg="#ecf0f1", bg="#2c3e50").pack(pady=20)
            
            # Create frame for treeview and scrollbar
            tree_frame = tk.Frame(audit_window, bg="#2c3e50")
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Create treeview with enhanced columns
            columns = ("Voter ID", "Candidate", "Timestamp", "Transaction Hash", "Block")
            tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=25)
            
            # Configure column headings and widths
            tree.heading("Voter ID", text="Voter ID")
            tree.heading("Candidate", text="Candidate")
            tree.heading("Timestamp", text="Vote Time")
            tree.heading("Transaction Hash", text="Transaction Hash")
            tree.heading("Block", text="Block #")
            
            tree.column("Voter ID", width=100)
            tree.column("Candidate", width=200)
            tree.column("Timestamp", width=150)
            tree.column("Transaction Hash", width=300)
            tree.column("Block", width=80)
            
            # Add scrollbars
            v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
            tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
            
            # Get audit data from database
            connection = create_connection()
            if connection:
                cursor = connection.cursor()
                cursor.execute("""
                    SELECT bv.voter_id, c.name, bv.voted_at, bv.transaction_hash, bv.block_number
                    FROM blockchain_votes bv
                    JOIN candidates c ON bv.candidate_id = c.id
                    ORDER BY bv.voted_at DESC
                """)
                records = cursor.fetchall()
                
                print(f"🔍 DEBUG: Found {len(records)} votes in audit trail")
                
                for record in records:
                    voter_id, candidate_name, voted_at, tx_hash, block_number = record
                    tree.insert("", tk.END, values=(
                        voter_id, 
                        candidate_name, 
                        voted_at.strftime("%Y-%m-%d %H:%M:%S"), 
                        tx_hash if tx_hash else "N/A",
                        block_number if block_number else "N/A"
                    ))
                
                connection.close()
            
            # Pack treeview and scrollbars
            tree.grid(row=0, column=0, sticky="nsew")
            v_scrollbar.grid(row=0, column=1, sticky="ns")
            h_scrollbar.grid(row=1, column=0, sticky="ew")
            
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            # Summary info
            summary_frame = tk.Frame(audit_window, bg="#2c3e50")
            summary_frame.pack(fill=tk.X, padx=20, pady=10)
            
            total_votes = len(records) if 'records' in locals() else 0
            tk.Label(summary_frame, text=f"Total Recorded Votes: {total_votes}", 
                    font=("Arial", 14, "bold"), fg="#ecf0f1", bg="#2c3e50").pack()
            
        except Exception as e:
            print(f"❌ DEBUG: Error showing audit trail: {e}")
            messagebox.showerror("Error", f"Error showing audit trail: {e}")


if __name__ == "__main__":
    print("🚀 Starting Blockchain Voting System...")
    print("🔧 Remember to run: DELETE FROM blockchain_votes; if testing fresh votes")
    print("=" * 60)
    
    root = tk.Tk()
    app = VotingSystem(root)
    root.mainloop()
