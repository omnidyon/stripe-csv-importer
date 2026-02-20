#!/usr/bin/env python3
"""
Stripe Product Manager - FINAL FIXED VERSION
Handles decimal amounts CORRECTLY
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import stripe
import threading
from pathlib import Path


class StripeManager:
    def __init__(self, root):
        self.root = root
        self.root.title("💳 Stripe Product Manager - FIXED")
        self.root.geometry("900x800")

        # Variables
        self.api_key = tk.StringVar()
        self.mode = tk.StringVar(value="test")
        self.action = tk.StringVar(value="import")
        self.products_file = tk.StringVar()
        self.prices_file = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        ttk.Label(main_frame, text="💳 Stripe Product Manager", font=('Arial', 20, 'bold')).pack(pady=(0, 20))

        # API Key Frame
        api_frame = ttk.LabelFrame(main_frame, text=" Stripe API Key ", padding="10")
        api_frame.pack(fill=tk.X, pady=10)

        ttk.Label(api_frame, text="Secret Key:").pack(anchor=tk.W)
        ttk.Entry(api_frame, textvariable=self.api_key, width=60, show="*").pack(fill=tk.X, pady=5)

        # Mode selection
        mode_frame = ttk.Frame(api_frame)
        mode_frame.pack(anchor=tk.W, pady=5)
        ttk.Radiobutton(mode_frame, text="🔵 Test Mode (Safe)", variable=self.mode, value="test").pack(side=tk.LEFT,
                                                                                                      padx=5)
        ttk.Radiobutton(mode_frame, text="🔴 Live Mode (REAL DATA)", variable=self.mode, value="live").pack(side=tk.LEFT,
                                                                                                           padx=5)

        # ACTION SELECTION
        action_frame = ttk.LabelFrame(main_frame, text=" 1. CHOOSE ACTION ", padding="10")
        action_frame.pack(fill=tk.X, pady=10)

        ttk.Radiobutton(action_frame, text="📦 IMPORT Products from CSV", variable=self.action, value="import",
                        command=self.toggle_action).pack(anchor=tk.W, pady=5)
        ttk.Radiobutton(action_frame, text="💣 DELETE All Products", variable=self.action, value="delete",
                        command=self.toggle_action).pack(anchor=tk.W, pady=5)

        # IMPORT SECTION
        self.import_frame = ttk.LabelFrame(main_frame, text=" 2. IMPORT FILES ", padding="10")
        self.import_frame.pack(fill=tk.X, pady=10)

        # Products file
        ttk.Label(self.import_frame, text="📁 Products CSV:").pack(anchor=tk.W, pady=(5, 0))
        prod_row = ttk.Frame(self.import_frame)
        prod_row.pack(fill=tk.X, pady=5)
        ttk.Entry(prod_row, textvariable=self.products_file, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(prod_row, text="Browse...", command=lambda: self.browse_file(self.products_file)).pack(side=tk.RIGHT,
                                                                                                          padx=(5, 0))

        # Prices file
        ttk.Label(self.import_frame, text="💰 Prices CSV:").pack(anchor=tk.W, pady=(10, 0))
        price_row = ttk.Frame(self.import_frame)
        price_row.pack(fill=tk.X, pady=5)
        ttk.Entry(price_row, textvariable=self.prices_file, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(price_row, text="Browse...", command=lambda: self.browse_file(self.prices_file)).pack(side=tk.RIGHT,
                                                                                                         padx=(5, 0))

        # Preview buttons
        preview_frame = ttk.Frame(self.import_frame)
        preview_frame.pack(anchor=tk.W, pady=10)
        ttk.Button(preview_frame, text="👁️ Preview Products", command=self.preview_products).pack(side=tk.LEFT, padx=5)
        ttk.Button(preview_frame, text="👁️ Preview Prices", command=self.preview_prices).pack(side=tk.LEFT, padx=5)

        # Selected files display
        self.prod_label = ttk.Label(self.import_frame, text="", foreground='blue')
        self.prod_label.pack(anchor=tk.W)
        self.price_label = ttk.Label(self.import_frame, text="", foreground='blue')
        self.price_label.pack(anchor=tk.W)

        # DELETE SECTION
        self.delete_frame = ttk.LabelFrame(main_frame, text=" 2. DELETE OPERATION ", padding="10")
        tk.Label(self.delete_frame, text="⚠️ WARNING: This will delete ALL products", fg='red',
                 font=('Arial', 10, 'bold')).pack(pady=10)
        ttk.Button(self.delete_frame, text="🔍 COUNT PRODUCTS FIRST", command=self.count_products).pack(pady=5)
        self.count_label = ttk.Label(self.delete_frame, text="")
        self.count_label.pack()
        self.delete_btn = tk.Button(self.delete_frame, text="💣 DELETE EVERYTHING", bg='red', fg='white',
                                    font=('Arial', 12, 'bold'), command=self.confirm_delete, state='disabled', height=2)
        self.delete_btn.pack(pady=20, fill=tk.X)
        self.delete_frame.pack_forget()

        # MAIN ACTION BUTTON
        self.action_btn = tk.Button(main_frame, text="🚀 IMPORT PRODUCTS & PRICES", font=('Arial', 14, 'bold'),
                                    bg='#635BFF', fg='white', command=self.start_action, height=2)
        self.action_btn.pack(fill=tk.X, pady=10)

        # Progress
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=5)

        # Log
        log_frame = ttk.LabelFrame(main_frame, text=" 📋 ACTIVITY LOG ")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, font=('Courier', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Log colors
        self.log_text.tag_config('error', foreground='red')
        self.log_text.tag_config('success', foreground='green')
        self.log_text.tag_config('warning', foreground='orange')
        self.log_text.tag_config('info', foreground='blue')

        # Status
        self.status = ttk.Label(main_frame, text="✅ Ready", relief=tk.SUNKEN)
        self.status.pack(fill=tk.X, pady=5)

        # Trace file changes
        self.products_file.trace('w', self.update_file_labels)
        self.prices_file.trace('w', self.update_file_labels)

    def update_file_labels(self, *args):
        if self.products_file.get():
            self.prod_label.config(text=f"   ✓ {Path(self.products_file.get()).name}")
        else:
            self.prod_label.config(text="   No file selected")

        if self.prices_file.get():
            self.price_label.config(text=f"   ✓ {Path(self.prices_file.get()).name}")
        else:
            self.price_label.config(text="   No file selected")

    def toggle_action(self):
        if self.action.get() == "import":
            self.delete_frame.pack_forget()
            self.import_frame.pack(fill=tk.X, pady=10)
            self.action_btn.config(text="🚀 IMPORT PRODUCTS & PRICES", bg='#635BFF')
        else:
            self.import_frame.pack_forget()
            self.delete_frame.pack(fill=tk.X, pady=10)
            self.action_btn.config(text="💣 DELETE ALL PRODUCTS", bg='red')

    def browse_file(self, var):
        filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if filename:
            var.set(filename)
            self.log(f"📁 Selected: {Path(filename).name}", 'info')

    def log(self, message, tag=None):
        self.log_text.insert(tk.END, message + '\n', tag)
        self.log_text.see(tk.END)
        self.root.update()

    def preview_products(self):
        if not self.products_file.get():
            messagebox.showwarning("Warning", "Select products file first")
            return
        try:
            import pandas as pd
            df = pd.read_csv(self.products_file.get())
            preview = f"📦 Products: {len(df)} rows\nColumns: {', '.join(df.columns[:5])}"
            messagebox.showinfo("Preview", preview)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def preview_prices(self):
        if not self.prices_file.get():
            messagebox.showwarning("Warning", "Select prices file first")
            return
        try:
            import pandas as pd
            df = pd.read_csv(self.prices_file.get())
            preview = f"💰 Prices: {len(df)} rows\nColumns: {', '.join(df.columns[:5])}"
            messagebox.showinfo("Preview", preview)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def count_products(self):
        if not self.api_key.get():
            messagebox.showerror("Error", "Enter API key")
            return
        try:
            stripe.api_key = self.api_key.get()
            products = stripe.Product.list(limit=100)
            self.count_label.config(text=f"📊 Found {len(products.data)} products")
            self.delete_btn.config(state='normal')
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def confirm_delete(self):
        if messagebox.askyesno("⚠️ Confirm", "Delete ALL products?"):
            thread = threading.Thread(target=self.delete_all)
            thread.daemon = True
            thread.start()

    def delete_all(self):
        self.action_btn.config(state='disabled')
        self.delete_btn.config(state='disabled')
        self.progress.start()
        self.log_text.delete(1.0, tk.END)

        stripe.api_key = self.api_key.get()
        deleted = 0
        failed = 0

        try:
            products = stripe.Product.list(limit=100)
            self.log(f"📦 Found {len(products.data)} products", 'info')

            for product in products.data:
                try:
                    # Get and delete prices first
                    prices = stripe.Price.list(product=product.id, limit=10)
                    for price in prices:
                        stripe.Price.modify(price.id, active=False)
                        self.log(f"  💰 Archived price", 'info')

                    # Delete product
                    stripe.Product.modify(product.id, active=False)
                    stripe.Product.delete(product.id)
                    deleted += 1
                    self.log(f"  ✅ Deleted: {product.name}", 'success')
                except Exception as e:
                    failed += 1
                    self.log(f"  ❌ Failed: {product.name} - {str(e)}", 'error')

            self.log(f"\n✨ Deleted {deleted} products, {failed} failed", 'success')
            messagebox.showinfo("Complete", f"Deleted {deleted} products\nFailed: {failed}")

        except Exception as e:
            self.log(f"❌ Error: {str(e)}", 'error')
            messagebox.showerror("Error", str(e))

        self.progress.stop()
        self.action_btn.config(state='normal')
        self.delete_btn.config(state='normal')

    def start_action(self):
        if not self.api_key.get():
            messagebox.showerror("Error", "Enter API key")
            return

        if self.action.get() == "import":
            if not self.products_file.get() or not self.prices_file.get():
                messagebox.showerror("Error", "Select both CSV files")
                return
            self.start_import()
        else:
            self.confirm_delete()

    def start_import(self):
        thread = threading.Thread(target=self.do_import)
        thread.daemon = True
        thread.start()

    def do_import(self):
        self.action_btn.config(state='disabled')
        self.progress.start()
        self.log_text.delete(1.0, tk.END)

        try:
            stripe.api_key = self.api_key.get()
            import pandas as pd

            self.log("📂 Reading CSV files...", 'info')
            products_df = pd.read_csv(self.products_file.get())
            prices_df = pd.read_csv(self.prices_file.get())

            self.log(f"📦 Loaded {len(products_df)} products", 'info')
            self.log(f"💰 Loaded {len(prices_df)} prices", 'info')

            # Create products
            self.log(f"\n📦 Creating products...", 'info')
            product_by_name = {}

            for idx, row in products_df.iterrows():
                # Get name
                name = None
                for col in ['name', 'Name', 'product_name']:
                    if col in row and pd.notna(row[col]):
                        name = str(row[col]).strip()
                        break

                if not name:
                    name = f"Product {idx + 1}"

                # Get description
                desc = ''
                for col in ['description', 'Description']:
                    if col in row and pd.notna(row[col]):
                        desc = str(row[col])
                        break

                try:
                    product = stripe.Product.create(
                        name=name,
                        description=desc,
                        active=True
                    )
                    product_by_name[name.lower()] = product.id
                    self.log(f"  ✅ {idx + 1}. {name}", 'success')
                except Exception as e:
                    self.log(f"  ❌ {idx + 1}. {name} - {str(e)}", 'error')

            # Create prices - FIXED AMOUNT CONVERSION
            self.log(f"\n💰 Creating prices...", 'info')
            price_count = 0
            unmatched = []

            for idx, row in prices_df.iterrows():
                try:
                    # Find product reference
                    product_ref = None
                    for col in ['product_name', 'Product Name', 'name', 'Name']:
                        if col in row and pd.notna(row[col]):
                            product_ref = str(row[col]).strip()
                            break

                    if not product_ref:
                        self.log(f"  ⚠️ {idx + 1}. No product reference", 'warning')
                        unmatched.append(f"Row {idx + 1}")
                        continue

                    # Match product (case insensitive)
                    product_ref_lower = product_ref.lower()

                    # Try exact match
                    if product_ref_lower in product_by_name:
                        product_id = product_by_name[product_ref_lower]
                    else:
                        # Try removing suffixes
                        matched = False
                        for suffix in ['_annual', '_semiannual', '_quarterly', '_monthly', '_yearly']:
                            if product_ref_lower.endswith(suffix):
                                base_name = product_ref_lower[:-len(suffix)]
                                if base_name in product_by_name:
                                    product_id = product_by_name[base_name]
                                    self.log(f"  🔍 Matched '{product_ref}' → '{base_name}'", 'info')
                                    matched = True
                                    break

                        if not matched:
                            self.log(f"  ⚠️ {idx + 1}. No match for: '{product_ref}'", 'warning')
                            unmatched.append(product_ref)
                            continue

                    # Get amount - FIXED CONVERSION HERE
                    amount = None
                    for col in ['Amount', 'amount', 'unit_amount', 'Unit amount']:
                        if col in row and pd.notna(row[col]):
                            amount = row[col]
                            break

                    if not amount:
                        self.log(f"  ⚠️ {idx + 1}. No amount", 'warning')
                        unmatched.append(f"{product_ref} (no amount)")
                        continue

                    # CORRECT AMOUNT CONVERSION:
                    # CSV amounts are ALREADY in cents (5031.60 = 5031 cents)
                    # So we just need to convert to integer
                    try:
                        # Convert to float first to handle "5031.60"
                        amount_float = float(amount)
                        # Round to nearest integer (5031.60 → 5032)
                        amount_cents = int(round(amount_float))
                        self.log(f"      Amount: {amount} → {amount_cents} cents = ${amount_cents / 100:.2f}", 'info')
                    except:
                        amount_cents = int(float(amount))

                    # Get currency
                    currency = 'usd'
                    for col in ['currency', 'Currency']:
                        if col in row and pd.notna(row[col]):
                            currency = str(row[col]).lower()
                            break

                    # Check if recurring
                    recurring = None
                    interval = None
                    for col in ['Interval', 'interval']:
                        if col in row and pd.notna(row[col]):
                            interval = str(row[col]).lower()
                            break

                    if interval and interval in ['month', 'year']:
                        recurring = {'interval': interval}
                        if 'Interval Count' in row and pd.notna(row['Interval Count']):
                            recurring['interval_count'] = int(row['Interval Count'])

                    # Create price
                    price_data = {
                        'product': product_id,
                        'unit_amount': amount_cents,
                        'currency': currency
                    }

                    if recurring:
                        price_data['recurring'] = recurring

                    stripe.Price.create(**price_data)
                    price_count += 1
                    self.log(f"  ✅ {idx + 1}. Price added for {product_ref}", 'success')

                except Exception as e:
                    self.log(f"  ❌ {idx + 1}. Error: {str(e)}", 'error')
                    unmatched.append(product_ref if 'product_ref' in locals() else 'Unknown')

            # Results
            self.log(f"\n{'=' * 50}", 'info')
            self.log(f"✨ IMPORT COMPLETE!", 'success')
            self.log(f"   Products: {len(product_by_name)}", 'success')
            self.log(f"   Prices: {price_count}", 'success')
            self.log(f"   Unmatched: {len(unmatched)}", 'warning')

            msg = f"Imported {len(product_by_name)} products and {price_count} prices"
            if unmatched:
                msg += f"\n{len(unmatched)} prices could not be matched"
            messagebox.showinfo("Success", msg)

        except Exception as e:
            self.log(f"\n❌ Import failed: {str(e)}", 'error')
            messagebox.showerror("Error", str(e))

        self.progress.stop()
        self.action_btn.config(state='normal')


if __name__ == "__main__":
    root = tk.Tk()
    app = StripeManager(root)
    root.mainloop()