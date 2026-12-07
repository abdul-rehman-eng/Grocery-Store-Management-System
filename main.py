import os
import csv
import uuid
import datetime
from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.list import OneLineListItem
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.factory import Factory
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from datetime import datetime
import collections
from itertools import combinations
from functools import partial
from signin import SignWindow

# Custom screen classes for each main section
class MenuScreen(Screen):
    pass

class InventoryScreen(Screen):
    def on_pre_enter(self):
        app = MDApp.get_running_app()
        app.load_inventory()
    pass

class BillingScreen(Screen):
    def on_pre_enter(self):
        app = MDApp.get_running_app()
        app.load_billing_products()
    pass

class ChatbotScreen(Screen):
    pass

class RecommendationScreen(Screen):
    def on_pre_enter(self):
        app = MDApp.get_running_app()
        app.populate_recommendation_dropdown()

# BillListItem for displaying items in the bill
class BillListItem(BoxLayout):
    product_name = StringProperty("")
    quantity = StringProperty("")
    price = StringProperty("")
    item_total = StringProperty("")
    product_code = StringProperty("")

Factory.register('BillListItem', cls=BillListItem)

class SignInScreen(Screen):
    pass

class MainAppScreen(Screen):
    pass

# Main application class
class GroceryApp(MDApp):
    # Class variables for state and cache
    current_billing_selection = None  # Stores selected product for billing
    inventory_data_for_billing = [] # Cache for product data
    rec_dropdown_items = []  # For recommendation dropdown
    rec_dropdown = None
   
    def get_nav_drawer(self):
        return self.main_screen.ids.nav_drawer

    def build(self):
        # Load all KV files
        Builder.load_file('signin.kv')
        Builder.load_file('kv_files/main.kv')
        self.title = "Grocery App"
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.accent_palette = "Teal"
        self.theme_cls.theme_style = "Light"
        self.sm = ScreenManager()
        self.signin_screen = SignInScreen(name='signin')
        self.main_screen = MainAppScreen(name='mainapp')
        self.signin_screen.add_widget(SignWindow())
        self.sm.add_widget(self.signin_screen)
        self.sm.add_widget(self.main_screen)
        self.sm.current = 'signin'
        return self.sm

    def on_start(self):
        # Only load these if we're on the main screen
        if self.sm.current == 'mainapp':
            self.load_inventory()
            self.load_billing_products()
            self.populate_recommendation_dropdown()
            self.populate_product_list_for_recommendation()

    def on_login_success(self):
        self.sm.current = 'mainapp'
        # Initialize the main screen components after switching
        self.load_inventory()
        self.load_billing_products()
        self.populate_recommendation_dropdown()
        self.populate_product_list_for_recommendation()

    def get_screen_manager(self):
        return self.main_screen.ids.screen_manager

    # Inventory management methods
    def load_inventory(self):
        try:
            inventory_list_widget = self.get_screen_manager().get_screen('inventory').ids.inventory_list
            inventory_list_widget.clear_widgets()
            
            # Read and display products
            with open("inventory.csv", "r", newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                for row in reader:
                    if all(k in row for k in ['code', 'name', 'quantity', 'price', 'description']):
                        inventory_item = Factory.InventoryListItem()
                        inventory_item.code = row['code']
                        inventory_item.product_name = row['name'].capitalize()
                        inventory_item.quantity = row['quantity']
                        inventory_item.price = row['price']
                        inventory_item.description = row['description']
                        inventory_item.product_key = row['code']
                        inventory_list_widget.add_widget(inventory_item)

        except Exception as e:
            print(f"Error loading inventory: {e}")
            MDDialog(title="Error", text=f"Failed to load inventory: {e}").open()

    def generate_unique_code(self):
        # Generate a unique 6-character product code
        return str(uuid.uuid4().hex)[:6] # 6 char hex unique code

    def fill_product_info(self, inventory_item_widget):
        # Fill the product info fields for editing
        screen = self.get_screen_manager().get_screen('inventory')
        screen.ids.product_input.text = inventory_item_widget.product_name
        screen.ids.code_input.text = inventory_item_widget.code  # Use the code property
        screen.ids.quantity_input.text = inventory_item_widget.quantity
        screen.ids.price_input.text = inventory_item_widget.price
        screen.ids.description_input.text = inventory_item_widget.description
        self.current_edit_product_code = inventory_item_widget.code  # Store code for update

    def add_new_product(self, name, quantity, price, description):
        # Add a new product to inventory
        product_name_cap = name.capitalize()
        new_code = self.generate_unique_code()

        # Add to UI
        inventory_item = Factory.InventoryListItem()
        inventory_item.code = new_code
        inventory_item.product_name = product_name_cap
        inventory_item.quantity = quantity
        inventory_item.price = price
        inventory_item.description = description
        inventory_item.product_key = new_code

        inventory_list_widget = self.get_screen_manager().get_screen('inventory').ids.inventory_list
        inventory_list_widget.add_widget(inventory_item)

        # Save to CSV
        file_exists = os.path.isfile("inventory.csv")
        fieldnames = ['code', 'name', 'quantity', 'price', 'description']
        try:
            needs_header = not file_exists or os.path.getsize("inventory.csv") == 0
            if not needs_header and file_exists:
                with open("inventory.csv", "r", newline='', encoding='utf-8') as f_check:
                    sniffer = csv.Sniffer()
                    try:
                        sample = f_check.read(1024)
                        f_check.seek(0)
                        if not sample.strip() or not sniffer.has_header(sample):
                             needs_header = True
                    except csv.Error:
                        needs_header = True
            with open("inventory.csv", "a", newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
                if needs_header:
                    writer.writeheader()
                writer.writerow({
                    'code': new_code, 'name': name, 'quantity': quantity,
                    'price': price, 'description': description
                })
        except Exception as e:
            print(f"Error writing new product to CSV: {e}")

    def update_product(self, original_code, new_name, new_quantity, new_price, new_description):
        # Update an existing product in inventory
        products = []
        updated_in_csv = False
        fieldnames = ['code', 'name', 'quantity', 'price', 'description']
        try:
            with open("inventory.csv", "r", newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                if reader.fieldnames:
                     fieldnames = reader.fieldnames
                for row in reader:
                    if row.get('code') == original_code:
                        row['name'] = new_name
                        row['quantity'] = new_quantity
                        row['price'] = new_price
                        row['description'] = new_description
                        updated_in_csv = True
                    products.append(row)
            if updated_in_csv:
                with open("inventory.csv", "w", newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
                    writer.writeheader()
                    writer.writerows(products)
            else:
                print(f"Product with code {original_code} not found in CSV for update.")
                return
        except Exception as e:
            print(f"Error updating product in CSV: {e}")
        # Update UI
        inventory_list_widget = self.get_screen_manager().get_screen('inventory').ids.inventory_list
        for item_widget in inventory_list_widget.children[:]:
            if hasattr(item_widget, 'product_key') and item_widget.product_key == original_code:
                item_widget.product_name = new_name.capitalize()
                item_widget.quantity = new_quantity
                item_widget.price = new_price
                item_widget.description = new_description
                break
        self.load_billing_products() # Refresh billing products in case price/name changed

    def add_item(self): # Corresponds to "Add/Update Item" button in Inventory
        # Add or update a product based on input fields
        screen = self.get_screen_manager().get_screen('inventory')
        name = screen.ids.product_input.text.strip()
        # Code is taken from self.current_edit_product_code if editing, else new one generated
        code_to_edit = getattr(self, 'current_edit_product_code', None)
        
        quantity = screen.ids.quantity_input.text.strip()
        price = screen.ids.price_input.text.strip()
        description = screen.ids.description_input.text.strip()

        if not name or not quantity or not price: # Description can be optional
            screen.ids.error_label.text = "Name, quantity, and price are required."
            return
        try:
            float(price)
            int(quantity)
        except ValueError:
            screen.ids.error_label.text = "Quantity must be integer, Price must be a number."
            return
            
        screen.ids.error_label.text = ""

        if code_to_edit:
            self.update_product(code_to_edit, name, quantity, price, description)
            self.current_edit_product_code = None # Reset after update
        else:
            self.add_new_product(name, quantity, price, description)

        # Clear input fields
        screen.ids.product_input.text = ''
        screen.ids.code_input.text = ''
        screen.ids.quantity_input.text = ''
        screen.ids.price_input.text = ''
        screen.ids.description_input.text = ''

    def delete_product(self, inventory_item_widget):
        # Delete a product from inventory
        product_code_to_delete = inventory_item_widget.code
        # Remove from CSV
        products = []
        deleted_from_csv = False
        fieldnames = ['code', 'name', 'quantity', 'price', 'description']
        try:
            with open("inventory.csv", "r", newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                if reader.fieldnames:
                    fieldnames = reader.fieldnames
                for row in reader:
                    if row.get('code') != product_code_to_delete:
                        products.append(row)
                    else:
                        deleted_from_csv = True
            if deleted_from_csv:
                with open("inventory.csv", "w", newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
                    writer.writeheader()
                    writer.writerows(products)
        except Exception as e:
            print(f"Error deleting product {product_code_to_delete} from CSV: {e}")
        # Remove from UI
        inventory_list_widget = self.get_screen_manager().get_screen('inventory').ids.inventory_list
        inventory_list_widget.remove_widget(inventory_item_widget)
        # Clear input fields if the deleted product was loaded for editing
        screen = self.get_screen_manager().get_screen('inventory')
        if getattr(self, 'current_edit_product_code', None) == product_code_to_delete:
            screen.ids.product_input.text = ''
            screen.ids.code_input.text = ''
            screen.ids.quantity_input.text = ''
            screen.ids.price_input.text = ''
            screen.ids.description_input.text = ''
            self.current_edit_product_code = None
        self.load_billing_products()  # Refresh billing products list

    def load_billing_products(self):
        try:
            billing_screen = self.get_screen_manager().get_screen('billing')
            product_list_widget = billing_screen.ids.billing_product_list
            product_list_widget.clear_widgets()
            self.inventory_data_for_billing.clear()

            if not os.path.exists("inventory.csv"):
                print("inventory.csv not found for billing.")
                return

            with open("inventory.csv", "r", newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                for row in reader:
                    if all(k in row for k in ['name', 'code', 'price', 'quantity']):
                        try:
                            if int(row['quantity']) <= 0:
                                continue
                        except ValueError:
                            continue
                        
                        product_name = row['name'].capitalize()
                        product_details = {
                            'code': row['code'],
                            'name': product_name,
                            'price': row['price'],
                            'available_quantity': int(row['quantity'])
                        }
                        self.inventory_data_for_billing.append(product_details)
                        
                        # Create a clickable item for the product list
                        item = OneLineListItem(text=f"{product_name} (Rs. {row['price']}, Stock: {row['quantity']})", on_release=lambda x, p=product_details: self.select_billing_product(p))
                        product_list_widget.add_widget(item)

            # Reset selection
            billing_screen.ids.billing_selected_product.text = "Product: -"
            billing_screen.ids.billing_selected_price.text = "Price: -"
            self.current_billing_selection = None
            billing_screen.ids.quantity_input_billing.text = ""

        except Exception as e:
            print(f"Error loading products for billing: {e}")
            MDDialog(title="Error", text=f"Failed to load products for billing: {e}").open()

    def select_billing_product(self, product):
        billing_screen = self.get_screen_manager().get_screen('billing')
        self.current_billing_selection = product
        billing_screen.ids.billing_selected_product.text = f"Product: {product['name']}"
        billing_screen.ids.billing_selected_price.text = f"Price: {product['price']}"
        billing_screen.ids.quantity_input_billing.text = ""

    def add_to_bill(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        quantity_text = billing_screen.ids.quantity_input_billing.text.strip()
        if not self.current_billing_selection:
            MDDialog(title="Error", text="Please select a product first.").open()
            return
        if not quantity_text.isdigit() or int(quantity_text) <= 0:
            MDDialog(title="Error", text="Please enter a valid quantity (>0)." ).open()
            return
        quantity_to_add = int(quantity_text)
        selected_product = self.current_billing_selection
        if quantity_to_add > selected_product['available_quantity']:
            MDDialog(title="Stock Alert", text=f"Not enough stock for {selected_product['name']}. Available: {selected_product['available_quantity']}, Requested: {quantity_to_add}.").open()
            return
        # Reduce stock immediately
        selected_product['available_quantity'] -= quantity_to_add
        # Update inventory_data_for_billing
        for prod in self.inventory_data_for_billing:
            if prod['code'] == selected_product['code']:
                prod['available_quantity'] = selected_product['available_quantity']
                break
        # Immediately update inventory.csv
        self._update_inventory_csv_stock(selected_product['code'], selected_product['available_quantity'])
        self.load_billing_products()  # Refresh product list to show new stock
        self.load_inventory()  # Refresh inventory screen to show new stock
        bill_list_widget = billing_screen.ids.bill_list_items
        # Check if already in bill, update quantity if so
        for item_widget in bill_list_widget.children:
            if hasattr(item_widget, 'product_code') and item_widget.product_code == selected_product['code']:
                current_qty_in_bill = int(item_widget.quantity)
                potential_total_qty = current_qty_in_bill + quantity_to_add
                item_widget.quantity = str(potential_total_qty)
                item_widget.item_total = f"{(float(item_widget.price) * potential_total_qty):.2f}"
                self.calculate_total()
                billing_screen.ids.quantity_input_billing.text = ""
                return
        # Add new BillListItem
        bill_item = Factory.BillListItem()
        bill_item.product_code = selected_product['code']
        bill_item.product_name = selected_product['name']
        bill_item.quantity = str(quantity_to_add)
        bill_item.price = selected_product['price']
        bill_item.item_total = f"{(float(selected_product['price']) * quantity_to_add):.2f}"
        bill_list_widget.add_widget(bill_item)
        self.calculate_total()
        billing_screen.ids.quantity_input_billing.text = ""

    def _update_inventory_csv_stock(self, code, new_quantity):
        # Helper to update the stock in inventory.csv for a given code
        products = []
        fieldnames = ['code', 'name', 'quantity', 'price', 'description']
        try:
            with open("inventory.csv", "r", newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                if reader.fieldnames:
                    fieldnames = reader.fieldnames
                for row in reader:
                    if row.get('code') == code:
                        row['quantity'] = str(new_quantity)
                    products.append(row)
            with open("inventory.csv", "w", newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
                writer.writeheader()
                writer.writerows(products)
        except Exception as e:
            print(f"Error updating inventory stock for {code}: {e}")

    def reset_billing_selection_inputs(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        billing_screen.ids.billing_selected_product.text = "Product: -"
        billing_screen.ids.billing_selected_price.text = "Price: -"
        billing_screen.ids.quantity_input_billing.text = ""
        self.current_billing_selection = None

    def remove_from_bill(self, bill_item_widget):
        billing_screen = self.get_screen_manager().get_screen('billing')
        bill_list_widget = billing_screen.ids.bill_list_items
        # Restore stock for the removed item
        code = bill_item_widget.product_code
        qty_to_restore = int(bill_item_widget.quantity)
        # Update in-memory inventory
        for prod in self.inventory_data_for_billing:
            if prod['code'] == code:
                prod['available_quantity'] += qty_to_restore
                break
        # Update inventory.csv
        self._update_inventory_csv_stock(code, prod['available_quantity'])
        # Refresh UI
        self.load_billing_products()
        self.load_inventory()
        # Remove from bill
        bill_list_widget.remove_widget(bill_item_widget)
        self.calculate_total()

    def calculate_total(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        bill_list_widget = billing_screen.ids.bill_list_items
        discount_text = billing_screen.ids.discount_input_billing.text.strip()
        
        discount_percentage = 0.0
        try:
            if discount_text:
                discount_percentage = float(discount_text)
            if not (0 <= discount_percentage <= 100):
                discount_percentage = 0.0 # Reset or cap
        except ValueError:
            discount_percentage = 0.0

        sub_total = 0.0
        for item_widget in bill_list_widget.children:
            try:
                # item_total is already price * quantity for that item
                sub_total += float(item_widget.item_total)
            except Exception as e:
                print(f"Error processing item {item_widget.product_name} in bill: {e}")
                continue
        
        total_after_discount = sub_total * (1 - discount_percentage / 100)
        billing_screen.ids.total_label_billing.text = f"{total_after_discount:.2f}"

    def generate_invoice_and_clear(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        bill_list_widget = billing_screen.ids.bill_list_items
        if not bill_list_widget.children:
            MDDialog(title="Empty Bill", text="Cannot generate invoice for an empty bill.").open()
            return
        # Save sales to selling.csv
        self.save_sales_to_csv(bill_list_widget)
        self.generate_invoice() # Display the invoice
        self.update_inventory_after_billing() # Update stock in CSV and UI
        self.clear_bill() # Clear UI for next bill

    def save_sales_to_csv(self, bill_list_widget):
        filename = "selling.csv"
        fieldnames = ['date', 'product_name', 'quantity']
        today = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        rows = []
        for item_widget in reversed(bill_list_widget.children):
            print(f"Saving: {item_widget.product_name}, {item_widget.quantity}")  # DEBUG
            rows.append({
                'date': today,
                'product_name': item_widget.product_name,
                'quantity': item_widget.quantity
            })
        file_exists = os.path.isfile(filename)
        try:
            with open(filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                if not file_exists or os.path.getsize(filename) == 0:
                    writer.writeheader()
                writer.writerows(rows)
            print(f"Wrote {len(rows)} rows to selling.csv")  # DEBUG
        except Exception as e:
            print(f"Error writing to selling.csv: {e}")

    def generate_invoice(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        bill_list_widget = billing_screen.ids.bill_list_items
        discount_text = billing_screen.ids.discount_input_billing.text.strip()
        discount_percentage = 0.0
        try:
            if discount_text:
                discount_percentage = float(discount_text)
            if not (0 <= discount_percentage <= 100):
                discount_percentage = 0.0
        except ValueError:
            discount_percentage = 0.0

        # Calculate totals
        sub_total = 0.0
        items_text = []
        for item_widget in bill_list_widget.children:
            try:
                sub_total += float(item_widget.item_total)
                items_text.append(f"{item_widget.product_name} x {item_widget.quantity} = Rs. {item_widget.item_total}")
            except Exception as e:
                print(f"Error processing item {item_widget.product_name} in invoice: {e}")
                continue

        total_after_discount = sub_total * (1 - discount_percentage / 100)
        
        # Create invoice text
        invoice_text = f"""
INVOICE
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
----------------------------------------
Items:
{chr(10).join(items_text)}
----------------------------------------
Subtotal: Rs. {sub_total:.2f}
Discount: {discount_percentage}%
Total: Rs. {total_after_discount:.2f}
----------------------------------------
Thank you for your business!
"""
        # Create and show invoice dialog
        invoice_label = MDLabel(
            text=invoice_text,
            halign="left",
            valign="top",
            size_hint_y=None,
            text_size=(None, None)
        )
        invoice_label.bind(texture_size=invoice_label.setter('size'))
        
        scroll_content = ScrollView(size_hint=(1, None), height="400dp")
        scroll_content.add_widget(invoice_label)
        
        if hasattr(self, 'invoice_dialog_instance') and self.invoice_dialog_instance:
            self.invoice_dialog_instance.dismiss()

        self.invoice_dialog_instance = MDDialog(
            title="Invoice",
            type="custom",
            content_cls=scroll_content,
            size_hint=(0.9, 0.8),
            buttons=[MDFlatButton(text="CLOSE", on_release=lambda x: self.invoice_dialog_instance.dismiss())]
        )
        self.invoice_dialog_instance.open()

    def update_inventory_after_billing(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        bill_list_widget = billing_screen.ids.bill_list_items
        billed_items_details = {} # {code: quantity_billed}
        for item_widget in bill_list_widget.children:
            billed_items_details[item_widget.product_code] = int(item_widget.quantity)
        if not billed_items_details:
            return
        all_products = []
        fieldnames = ['code', 'name', 'quantity', 'price', 'description']
        try:
            with open("inventory.csv", "r", newline='', encoding='utf-8') as f_read:
                reader = csv.DictReader(f_read, delimiter=';')
                if reader.fieldnames:
                    fieldnames = reader.fieldnames
                for row in reader:
                    product_code = row.get('code')
                    if product_code in billed_items_details:
                        try:
                            current_qty = int(row['quantity'])
                            billed_qty = billed_items_details[product_code]
                            row['quantity'] = str(max(0, current_qty - billed_qty))
                        except ValueError:
                            print(f"Warning: Non-integer quantity for product code {product_code} in inventory.")
                    all_products.append(row)
            with open("inventory.csv", "w", newline='', encoding='utf-8') as f_write:
                writer = csv.DictWriter(f_write, fieldnames=fieldnames, delimiter=';')
                writer.writeheader()
                writer.writerows(all_products)
            print("Inventory updated successfully after billing.")
            self.load_billing_products() # Refresh available products list for next bill
            self.load_inventory() # Refresh inventory screen if user navigates there
        except Exception as e:
            print(f"Error updating inventory after billing: {e}")
            MDDialog(title="Inventory Update Error", text=f"Could not update inventory: {e}").open()

    def clear_bill(self):
        billing_screen = self.get_screen_manager().get_screen('billing')
        billing_screen.ids.bill_list_items.clear_widgets()
        billing_screen.ids.discount_input_billing.text = "0"
        # calculate_total will be implicitly called by discount change or explicitly if needed
        self.calculate_total() # To reset total_label_billing based on empty list and 0 discount
        self.reset_billing_selection_inputs()
        print("Billing screen cleared for next transaction.")

    def populate_recommendation_dropdown(self):
        # Populate dropdown with unique products from selling.csv
        try:
            products = set()
            if os.path.exists('selling.csv'):
                with open('selling.csv', 'r', encoding='utf-8') as f:
                    f.seek(0)
                    import csv
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('product_name'):
                            products.add(row['product_name'].capitalize())
            self.rec_dropdown_items = sorted(products)
        except Exception as e:
            print(f"Error populating recommendation dropdown: {e}")
            self.rec_dropdown_items = []

    def open_recommendation_dropdown(self):
        from kivymd.uix.menu import MDDropdownMenu
        from functools import partial
        screen = self.get_screen_manager().get_screen('recommendation')
        if self.rec_dropdown:
            self.rec_dropdown.dismiss()
        menu_items = [
            {"text": "All Products", "on_release": partial(self.set_rec_dropdown_text, "All Products")}
        ] + [
            {"text": prod, "on_release": partial(self.set_rec_dropdown_text, prod)}
            for prod in self.rec_dropdown_items
        ]
        self.rec_dropdown = MDDropdownMenu(
            caller=screen.ids.rec_product_dropdown,
            items=menu_items,
            width_mult=4,
        )
        self.rec_dropdown.open()

    def set_rec_dropdown_text(self, text):
        screen = self.get_screen_manager().get_screen('recommendation')
        screen.ids.rec_product_dropdown.text = text
        if self.rec_dropdown:
            self.rec_dropdown.dismiss()

    def show_recommendations(self):
        screen = self.get_screen_manager().get_screen('recommendation')
        selected_product = screen.ids.rec_product_dropdown.text
        recommendations = self.get_product_recommendations(selected_product)
        rec_list = screen.ids.recommendation_list
        rec_list.clear_widgets()
        from kivymd.uix.card import MDCard
        from kivymd.uix.label import MDLabel
        from kivymd.uix.boxlayout import MDBoxLayout
        if not recommendations:
            rec_list.add_widget(MDLabel(text="No recommendations found.", halign="center", theme_text_color="Hint"))
            return
        for rec in recommendations:
            card = MDCard(orientation="vertical", padding=12, size_hint_y=None, height="80dp", elevation=4, radius=[12,12,12,12])
            card.add_widget(MDLabel(text=rec, halign="left", theme_text_color="Primary", font_style="Subtitle1"))
            rec_list.add_widget(card)

    def get_product_recommendations(self, selected_product):
        # Analyze selling.csv for commonly bought-together products (by date)
        import collections
        from itertools import combinations
        sales_by_date = collections.defaultdict(list)
        try:
            if not os.path.exists('selling.csv'):
                return []
            with open('selling.csv', 'r', encoding='utf-8') as f:
                f.seek(0)
                import csv
                reader = csv.DictReader(f)
                for row in reader:
                    date = row.get('date', '').split(' ')[0]  # Use only the date part
                    prod = row.get('product_name')
                    if prod:
                        sales_by_date[date].append(prod.capitalize())
            # Count pairs
            pair_counts = collections.Counter()
            for prods in sales_by_date.values():
                prods = list(set(prods))  # Unique per day
                for a, b in combinations(sorted(prods), 2):
                    pair_counts[(a, b)] += 1
            # If a product is selected, filter pairs
            if selected_product and selected_product != "All Products":
                related = [(b if a == selected_product else a, count)
                           for (a, b), count in pair_counts.items()
                           if a == selected_product or b == selected_product]
                related.sort(key=lambda x: -x[1])
                return [f"Customers who bought {selected_product} also bought {prod} ({count} times)" for prod, count in related[:5]]
            else:
                # Show top pairs overall
                top_pairs = pair_counts.most_common(5)
                return [f"{a} and {b} are often bought together ({count} times)" for (a, b), count in top_pairs]
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return []

    def populate_product_list_for_recommendation(self):
        screen = self.get_screen_manager().get_screen('recommendation')
        product_list_widget = screen.ids.product_list_recommendation
        product_list_widget.clear_widgets()
        products = set()
        self.product_list_items = []  # Store references to list items
        try:
            if os.path.exists('selling.csv'):
                with open('selling.csv', 'r', encoding='utf-8') as f:
                    import csv
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('product_name'):
                            products.add(row['product_name'].capitalize())
            if not products and os.path.exists('inventory.csv'):
                with open('inventory.csv', 'r', encoding='utf-8') as f:
                    import csv
                    reader = csv.DictReader(f, delimiter=';')
                    for row in reader:
                        if row.get('name'):
                            products.add(row['name'].capitalize())
        except Exception as e:
            print(f"Error populating product list: {e}")
        from kivymd.uix.button import MDRectangleFlatButton
        for prod in sorted(products):
            item = MDRectangleFlatButton(text=prod, on_release=lambda x, p=prod: self.select_product_for_recommendation(p), size_hint_x=1, md_bg_color=(1,1,1,1))
            self.product_list_items.append(item)
            product_list_widget.add_widget(item)
        # Add 'All Products' option
        all_item = MDRectangleFlatButton(text="All Products", on_release=lambda x: self.select_product_for_recommendation("All Products"), size_hint_x=1, md_bg_color=(1,1,1,1))
        self.product_list_items.append(all_item)
        product_list_widget.add_widget(all_item)
        self.selected_product_for_recommendation = "All Products"
        self.update_product_list_highlight()

    def select_product_for_recommendation(self, product):
        self.selected_product_for_recommendation = product
        self.update_product_list_highlight()

    def update_product_list_highlight(self):
        # Highlight the selected product in the list
        for item in getattr(self, 'product_list_items', []):
            if item.text == self.selected_product_for_recommendation:
                item.text_color = (1, 1, 1, 1)  # White text
                item.md_bg_color = (0.2, 0.8, 0.2, 1)  # Green background
            else:
                item.text_color = (0, 0, 0, 1)  # Black text
                item.md_bg_color = (1, 1, 1, 1)  # White background

    def show_recommendations_for_selected(self):
        product = getattr(self, 'selected_product_for_recommendation', "All Products")
        screen = self.get_screen_manager().get_screen('recommendation')
        recommendations = self.get_product_recommendations(product)
        rec_list = screen.ids.recommendation_list
        rec_list.clear_widgets()
        from kivymd.uix.card import MDCard
        from kivymd.uix.label import MDLabel
        if not recommendations:
            rec_list.add_widget(MDLabel(text="No recommendations found.", halign="center", theme_text_color="Hint"))
            return
        for rec in recommendations:
            card = MDCard(orientation="vertical", padding=12, size_hint_y=None, height="80dp", elevation=4, radius=[12,12,12,12])
            card.add_widget(MDLabel(text=rec, halign="left", theme_text_color="Primary", font_style="Subtitle1"))
            rec_list.add_widget(card)

    def on_chatbot_send(self, *args, **kwargs):
        screen = self.get_screen_manager().get_screen('chatbot')
        user_input = screen.ids.chatbot_input.text.strip()
        if not user_input:
            return
        # Add user message to chat history
        self.add_chat_message(user_input, sender='user')
        # Simple logic for canned responses
        response = self.generate_chatbot_response(user_input)
        self.add_chat_message(response, sender='bot')
        screen.ids.chatbot_input.text = ''
        self.scroll_to_latest()

    def add_chat_message(self, message, sender='user'):
        from kivymd.uix.card import MDCard
        from kivymd.uix.boxlayout import MDBoxLayout
        from kivymd.uix.label import MDLabel
        from kivy.utils import get_color_from_hex
        screen = self.get_screen_manager().get_screen('chatbot')
        chat_history = screen.ids.chatbot_history
        # Choose color and alignment
        if sender == 'user':
            color = get_color_from_hex('#4CAF50')  # Green
            halign = 'right'
        else:
            color = get_color_from_hex('#2196F3')  # Blue
            halign = 'left'
        # Create a card for the bubble
        card = MDCard(md_bg_color=color, padding=[12, 8, 12, 8], size_hint_x=None, width=500, elevation=2, radius=[12,12,12,12])
        label = MDLabel(text=message, halign=halign, theme_text_color='Custom', text_color=(1,1,1,1), size_hint_x=1)
        card.add_widget(label)
        # Align bubble left or right
        box = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=card.height, padding=[0, 4, 0, 4])
        if sender == 'user':
            box.add_widget(MDBoxLayout(size_hint_x=0.3))  # Spacer
            box.add_widget(card)
        else:
            box.add_widget(card)
            box.add_widget(MDBoxLayout(size_hint_x=0.3))  # Spacer
        chat_history.add_widget(box)

    def generate_chatbot_response(self, user_input):
        user_input = user_input.lower()
        if "restock" in user_input or "low stock" in user_input:
            # Analyze inventory for low stock
            try:
                import csv
                low_stock = []
                with open("inventory.csv", "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f, delimiter=';')
                    for row in reader:
                        try:
                            if int(row['quantity']) <= 5:
                                low_stock.append(f"{row['name']} (Stock: {row['quantity']})")
                        except Exception:
                            continue
                if low_stock:
                    return "You should restock these items: " + ", ".join(low_stock)
                else:
                    return "All items are sufficiently stocked."
            except Exception as e:
                return f"Error analyzing inventory: {e}"
        elif "best seller" in user_input or "selling well" in user_input:
            # Analyze selling.csv for most sold products
            try:
                import csv
                from collections import Counter
                sales = Counter()
                with open("selling.csv", "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        prod = row.get("product_name")
                        qty = int(row.get("quantity", 1))
                        if prod:
                            sales[prod] += qty
                if sales:
                    best = sales.most_common(3)
                    return "Top selling products: " + ", ".join([f"{p} ({q} sold)" for p, q in best])
                else:
                    return "No sales data found."
            except Exception as e:
                return f"Error analyzing sales: {e}"
        elif "inventory" in user_input:
            return "You can manage your inventory from the Inventory screen. Add, update, or delete products as needed."
        elif "bill" in user_input or "billing" in user_input:
            return "To create a bill, go to the Billing screen, select products, and generate an invoice."
        elif "recommend" in user_input or "combination" in user_input:
            return "The Recommendations screen shows products that are commonly bought together."
        elif "hello" in user_input or "hi" in user_input:
            return "Hello! How can I help you with your grocery store today?"
        else:
            return "I'm here to help with inventory, billing, and recommendations. Ask me anything about your store!"

    def scroll_to_latest(self):
        # Scroll the chat to the latest message
        screen = self.get_screen_manager().get_screen('chatbot')
        scroll = screen.ids.chatbot_scroll
        chat_history = screen.ids.chatbot_history
        scroll.scroll_y = 0

if __name__ == '__main__':
    GroceryApp().run()