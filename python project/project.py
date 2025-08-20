import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import pandas as pd

# --- Finnhub setup ---
API_KEY = "d2hn0d1r01qqpjgoteo0d2hn0d1r01qqpjgoteog"
BASE_URL = "https://finnhub.io/api/v1"

US30_TICKERS = ["AAPL", "MSFT", "GS", "BA", "JPM", "UNH", "V", "MCD", "NKE", "INTC"]
NAS100_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "ADBE", "PEP", "NFLX"]

COMPANY_CACHE = {}

def get_company_name(symbol):
    if symbol in COMPANY_CACHE:
        return COMPANY_CACHE[symbol]
    try:
        res = requests.get(f"{BASE_URL}/stock/profile2", params={"symbol": symbol, "token": API_KEY}).json()
        name = res.get("name", symbol)
    except:
        name = symbol
    COMPANY_CACHE[symbol] = name
    return name

def get_earnings(symbol):
    try:
        res = requests.get(f"{BASE_URL}/stock/earnings", params={"symbol": symbol, "token": API_KEY}).json()
        return res
    except:
        return []

def get_price_and_change(symbol):
    try:
        res = requests.get(f"{BASE_URL}/quote", params={"symbol": symbol, "token": API_KEY}).json()
        current = res.get("c")
        previous = res.get("pc")
        change_percent = ((current - previous) / previous * 100) if current and previous else 0
        return current, change_percent
    except:
        return None, 0

def fetch_index_earnings(tickers, max_reports=5):
    results = []
    for ticker in tickers:
        name = get_company_name(ticker)
        earnings = get_earnings(ticker)
        current_price, change_percent = get_price_and_change(ticker)
        for e in earnings[:max_reports]:
            results.append({
                "Company": name,
                "Ticker": ticker,
                "Period": e.get("period"),
                "Actual EPS": e.get("actual"),
                "Estimate EPS": e.get("estimate"),
                "Price": current_price,
                "% Change": change_percent
            })
    df = pd.DataFrame(results)
    return df

class EarningsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Franc_07 Trades - US30 & NAS100 Earnings Viewer")
        self.root.geometry("1150x600")
        self.root.configure(bg="#1e1e1e")

        tk.Label(root, text="Franc_07 Trades", font=("Arial", 20, "bold"), fg="cyan", bg="#1e1e1e").pack(pady=10)

        # API Entry
        tk.Label(root, text="API Key:", fg="white", bg="#1e1e1e").pack(anchor="w", padx=10)
        self.api_entry = tk.Entry(root, width=60, show="*")
        self.api_entry.insert(0, API_KEY)
        self.api_entry.pack(padx=10, pady=5)

        # Index selection
        tk.Label(root, text="Select Index:", fg="white", bg="#1e1e1e").pack(anchor="w", padx=10)
        self.index_choice = ttk.Combobox(root, values=["US30", "NAS100"])
        self.index_choice.current(1)
        self.index_choice.pack(padx=10, pady=5)

        # Fetch button
        self.fetch_btn = tk.Button(root, text="Fetch Earnings", command=self.fetch_data, bg="#3e3e3e", fg="white")
        self.fetch_btn.pack(pady=10)

        # Average % Change
        self.avg_label = tk.Label(root, text="Average % Change: 0.00%", font=("Arial", 12, "bold"), fg="cyan", bg="#1e1e1e")
        self.avg_label.pack(pady=5)

        # Summary frame
        self.summary_frame = tk.Frame(root, bg="#1e1e1e")
        self.summary_frame.pack(pady=5)
        self.beats_label = tk.Label(self.summary_frame, text="Beats: 0", font=("Arial", 12, "bold"), fg="lime", bg="#1e1e1e")
        self.beats_label.pack(side="left", padx=10)
        self.misses_label = tk.Label(self.summary_frame, text="Misses: 0", font=("Arial", 12, "bold"), fg="red", bg="#1e1e1e")
        self.misses_label.pack(side="left", padx=10)
        self.neutral_label = tk.Label(self.summary_frame, text="Neutral: 0", font=("Arial", 12, "bold"), fg="cyan", bg="#1e1e1e")
        self.neutral_label.pack(side="left", padx=10)

        # Treeview
        self.tree = ttk.Treeview(
            root,
            columns=("Period","Actual","Estimate","Price","% Change"),
            show="tree headings"
        )
        self.tree.heading("#0", text="Company")
        self.tree.column("#0", width=220, anchor="w")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        # Row coloring
        self.tree.tag_configure("row_positive", background="#003300", foreground="lime")
        self.tree.tag_configure("row_negative", background="#330000", foreground="red")
        self.tree.tag_configure("row_neutral", background="#2e2e2e", foreground="cyan")

        # % Change column coloring
        self.tree.tag_configure("change_positive", foreground="lime", background="#002200")
        self.tree.tag_configure("change_negative", foreground="red", background="#220000")
        self.tree.tag_configure("change_neutral", foreground="cyan", background="#1e1e1e")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.export_btn = tk.Button(root, text="Export to Excel", command=self.export_excel, bg="#3e3e3e", fg="white")
        self.export_btn.pack(pady=10)

        # Position Size Calculator
        self.calc_frame = tk.LabelFrame(root, text="Position Size Calculator", fg="cyan", bg="#1e1e1e")
        self.calc_frame.place(x=1150-340, y=50, width=330, height=220)

        tk.Label(self.calc_frame, text="Account Size ($):", fg="white", bg="#1e1e1e").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.account_entry = tk.Entry(self.calc_frame, width=12)
        self.account_entry.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(self.calc_frame, text="Risk %:", fg="white", bg="#1e1e1e").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.risk_entry = tk.Entry(self.calc_frame, width=12)
        self.risk_entry.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(self.calc_frame, text="Stoploss (pips):", fg="white", bg="#1e1e1e").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.stop_entry = tk.Entry(self.calc_frame, width=12)
        self.stop_entry.grid(row=2, column=1, padx=5, pady=2)

        tk.Label(self.calc_frame, text="Index:", fg="white", bg="#1e1e1e").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.calc_index_choice = ttk.Combobox(self.calc_frame, values=["US30", "NAS100"], width=10)
        self.calc_index_choice.current(0)
        self.calc_index_choice.grid(row=3, column=1, padx=5, pady=2)

        self.calc_btn = tk.Button(self.calc_frame, text="Calculate", command=self.calculate_position, bg="#3e3e3e", fg="white")
        self.calc_btn.grid(row=4, column=0, columnspan=2, pady=5)

        self.result_label = tk.Label(self.calc_frame, text="", fg="lime", bg="#1e1e1e",
                                     font=("Arial", 10, "bold"), wraplength=310, justify="left")
        self.result_label.grid(row=5, column=0, columnspan=2, pady=5)

        self.df = pd.DataFrame()

        # Refresh prices every 5 minutes (300000 ms)
        self.root.after(300000, self.refresh_prices)

    def fetch_data(self):
        global API_KEY
        API_KEY = self.api_entry.get().strip()
        index = self.index_choice.get()
        tickers = US30_TICKERS if index == "US30" else NAS100_TICKERS

        try:
            self.df = fetch_index_earnings(tickers)

            # Average % Change
            if not self.df.empty:
                avg_change = self.df["% Change"].mean()
                self.avg_label.config(text=f"Average % Change: {avg_change:.2f}%")
                if avg_change > 0:
                    self.avg_label.config(fg="lime")
                elif avg_change < 0:
                    self.avg_label.config(fg="red")
                else:
                    self.avg_label.config(fg="cyan")
            else:
                self.avg_label.config(text="Average % Change: 0.00%", fg="cyan")

            for row in self.tree.get_children():
                self.tree.delete(row)

            beats, misses, neutral = 0, 0, 0

            for company, group in self.df.groupby("Company"):
                beat_count = sum((r["Actual EPS"] or 0) > (r["Estimate EPS"] or 0) for _, r in group.iterrows())
                miss_count = sum((r["Actual EPS"] or 0) < (r["Estimate EPS"] or 0) for _, r in group.iterrows())
                neutral_count = sum((r["Actual EPS"] or 0) == (r["Estimate EPS"] or 0) for _, r in group.iterrows())

                if beat_count > miss_count:
                    parent_tag = "row_positive"
                    arrow = "↑"
                elif miss_count > beat_count:
                    parent_tag = "row_negative"
                    arrow = "↓"
                else:
                    parent_tag = "row_neutral"
                    arrow = "→"

                parent_id = self.tree.insert("", "end", text=f"{arrow} {company}", tags=(parent_tag,))

                for _, r in group.iterrows():
                    if r["Actual EPS"] > r["Estimate EPS"]:
                        row_tag = "row_positive"
                        beats += 1
                    elif r["Actual EPS"] < r["Estimate EPS"]:
                        row_tag = "row_negative"
                        misses += 1
                    else:
                        row_tag = "row_neutral"
                        neutral += 1

                    # % Change column coloring
                    change_tag = "change_positive" if r["% Change"] > 0 else "change_negative" if r["% Change"] < 0 else "change_neutral"

                    self.tree.insert(parent_id, "end",
                                     values=(r["Period"], r["Actual EPS"], r["Estimate EPS"],
                                             r["Price"], f"{r['% Change']:.2f}%"),
                                     tags=(row_tag, change_tag))

            self.beats_label.config(text=f"Beats: {beats}")
            self.misses_label.config(text=f"Misses: {misses}")
            self.neutral_label.config(text=f"Neutral: {neutral}")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh_prices(self):
        if self.df.empty:
            self.root.after(300000, self.refresh_prices)
            return

        for parent in self.tree.get_children():
            for child in self.tree.get_children(parent):
                ticker_val = self.tree.item(child)["values"]
                ticker = self.df.iloc[0]["Ticker"]  # approximate ticker for demo
                current_price, change_percent = get_price_and_change(ticker)
                ticker_val[3] = current_price
                ticker_val[4] = f"{change_percent:.2f}%"

                # % Change coloring
                change_tag = "change_positive" if change_percent > 0 else "change_negative" if change_percent < 0 else "change_neutral"

                self.tree.item(child, values=ticker_val, tags=(change_tag,))

        self.root.after(300000, self.refresh_prices)

    def export_excel(self):
        if self.df.empty:
            messagebox.showwarning("No Data", "Fetch data first before exporting.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files","*.xlsx")])
        if file_path:
            self.df.to_excel(file_path, index=False)
            messagebox.showinfo("Success", f"Data exported to {file_path}")

    def calculate_position(self):
        try:
            account = float(self.account_entry.get())
            risk_percent = float(self.risk_entry.get())
            stoploss = float(self.stop_entry.get())
            index = self.calc_index_choice.get()

            pip_value = 1
            risk_amount = account * (risk_percent / 100)
            position_size = risk_amount / (stoploss * pip_value)
            self.result_label.config(text=f"Position Size: {position_size:.2f} units")
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = EarningsApp(root)
    root.mainloop()

