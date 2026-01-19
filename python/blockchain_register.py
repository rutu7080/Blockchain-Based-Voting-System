from web3 import Web3
import tkinter as tk
from tkinter import messagebox
import json

# Connect to local Hardhat blockchain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

if w3.is_connected():
    print("✅ Connected to Hardhat Blockchain")
else:
    print("❌ Connection failed")

# Replace with your deployed contract address
CONTRACT_ADDRESS = "PASTE_YOUR_CONTRACT_ADDRESS"

# Load ABI
with open("Voting_abi.json") as f:
    abi = json.load(f)

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=abi)
account = w3.eth.accounts[0]

# Tkinter UI
root = tk.Tk()
root.title("Blockchain Candidate Registration")
root.state('zoomed')
root.configure(bg="#121212")

title = tk.Label(root, text="🗳️ Blockchain Voting - Add Candidates", font=("Arial", 28, "bold"), fg="white", bg="#121212")
title.pack(pady=20)

entry = tk.Entry(root, font=("Arial", 20), width=40)
entry.pack(pady=10)

def add_candidate():
    name = entry.get().strip()
    if not name:
        messagebox.showwarning("Warning", "Candidate name cannot be empty!")
        return
    tx = contract.functions.addCandidate(name).transact({'from': account})
    w3.eth.wait_for_transaction_receipt(tx)
    messagebox.showinfo("Success", f"Candidate '{name}' added to blockchain!")
    entry.delete(0, tk.END)

def start_voting():
    import subprocess
    subprocess.Popen(["python", "blockchain_vote.py"])
    root.destroy()

tk.Button(root, text="Add Candidate", command=add_candidate, font=("Arial", 18), bg="#4CAF50", fg="white", width=20).pack(pady=10)
tk.Button(root, text="Start Voting", command=start_voting, font=("Arial", 18), bg="#2196F3", fg="white", width=20).pack(pady=10)

root.mainloop()
