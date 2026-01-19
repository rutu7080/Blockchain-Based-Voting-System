from web3 import Web3
import tkinter as tk
from tkinter import messagebox
import json

# Connect to Hardhat blockchain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

if w3.is_connected():
    print("✅ Connected to Hardhat Blockchain")
else:
    print("❌ Connection failed")

CONTRACT_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

with open("Voting_abi.json") as f:
    abi = json.load(f)

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=abi)
account = w3.eth.accounts[1]  # Different account for voting

root = tk.Tk()
root.title("Blockchain Voting System")
root.state('zoomed')
root.configure(bg="#121212")

title = tk.Label(root, text="🗳️ Cast Your Vote", font=("Arial", 28, "bold"), fg="white", bg="#121212")
title.pack(pady=20)

candidate_var = tk.IntVar()

def load_candidates():
    for widget in frame.winfo_children():
        widget.destroy()
    count = contract.functions.candidatesCount().call()
    for i in range(count):
        name, votes = contract.functions.getCandidate(i).call()
        tk.Radiobutton(frame, text=f"{name} ({votes} votes)", variable=candidate_var,
                       value=i, font=("Arial", 18), bg="#121212", fg="white",
                       selectcolor="#1E88E5", activebackground="#121212").pack(anchor="w", pady=5)

def submit_vote():
    selected = candidate_var.get()
    try:
        tx = contract.functions.vote(selected).transact({'from': account})
        w3.eth.wait_for_transaction_receipt(tx)
        messagebox.showinfo("Success", "Vote submitted successfully!")
        load_candidates()
    except Exception as e:
        messagebox.showerror("Error", str(e))

def show_results():
    result_window = tk.Toplevel(root)
    result_window.title("Voting Results")
    result_window.state('zoomed')
    result_window.configure(bg="#1E1E1E")

    tk.Label(result_window, text="🏆 Final Blockchain Voting Results 🏆",
             font=("Arial", 28, "bold"), bg="#1E1E1E", fg="#FFD700").pack(pady=30)

    count = contract.functions.candidatesCount().call()
    for i in range(count):
        name, votes = contract.functions.getCandidate(i).call()
        tk.Label(result_window, text=f"{name} — {votes} votes", font=("Arial", 22),
                 bg="#1E1E1E", fg="white").pack(pady=8)

frame = tk.Frame(root, bg="#121212")
frame.pack(pady=20)

load_candidates()

tk.Button(root, text="Submit Vote", command=submit_vote, font=("Arial", 18),
          bg="#4CAF50", fg="white", width=20).pack(pady=10)

tk.Button(root, text="Show Results", command=show_results, font=("Arial", 18),
          bg="#FF9800", fg="white", width=20).pack(pady=10)

root.mainloop()
