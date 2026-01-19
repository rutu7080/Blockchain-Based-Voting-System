import tkinter as tk
import tkinter.messagebox as messagebox

from web3 import Web3
import json

# Connect to Hardhat blockchain
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

if not w3.is_connected():
    print("❌ Could not connect to blockchain.")
    exit()

print("✅ Connected to Hardhat Blockchain")

# Deployed contract address
contract_address = "0x959922bE3CAee4b8Cd9a407cc3ac1C251C2007B1"

# Load ABI
with open("Voting_abi.json") as f:
    abi = json.load(f)

contract = w3.eth.contract(address=contract_address, abi=abi)
accounts = w3.eth.accounts  # List of accounts
current_account_idx = 0  # For sequential voting

# Tkinter GUI
root = tk.Tk()
root.title("Vote Candidates")
root.state('zoomed')

selected_candidate = tk.IntVar(value=-1)

tk.Label(root, text="Select a Candidate to Vote", font=("Arial", 18)).pack(pady=20)
candidate_frame = tk.Frame(root)
candidate_frame.pack(pady=10)

def load_candidates():
    # Clear previous radio buttons
    for widget in candidate_frame.winfo_children():
        widget.destroy()

    count = contract.functions.candidatesCount().call()
    for i in range(count):
        name, votes = contract.functions.getCandidate(i).call()
        tk.Radiobutton(candidate_frame, text=name, variable=selected_candidate, value=i, font=("Arial", 16)).pack(anchor='w', pady=5)

def submit_vote():
    global current_account_idx
    idx = selected_candidate.get()
    if idx == -1:
        messagebox.showerror("Error", "Select a candidate!")
        return
    if current_account_idx >= len(accounts):
        messagebox.showerror("Error", "No more accounts left to vote.")
        return
    account = accounts[current_account_idx]
    try:
        tx = contract.functions.vote(idx).transact({'from': account})
        w3.eth.wait_for_transaction_receipt(tx)
        messagebox.showinfo("Success", f"✅ Vote submitted from account {account}!")
        current_account_idx += 1  # Move to next account
        show_results()
    except Exception as e:
        messagebox.showerror("Error", f"❌ {e}")

def show_results():
    result_window = tk.Toplevel(root)
    result_window.title("Voting Results")
    result_window.state('zoomed')

    tk.Label(result_window, text="📊 Voting Results", font=("Arial", 20)).pack(pady=20)
    for i in range(contract.functions.candidatesCount().call()):
        name, votes = contract.functions.getCandidate(i).call()
        tk.Label(result_window, text=f"{name} — Votes: {votes}", font=("Arial", 16)).pack(pady=5)

tk.Button(root, text="Submit Vote", font=("Arial", 16), command=submit_vote).pack(pady=20)
tk.Button(root, text="Refresh Candidates", font=("Arial", 14), command=load_candidates).pack(pady=10)

load_candidates()  # initial load
root.mainloop()
