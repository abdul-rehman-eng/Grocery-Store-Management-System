import os
import pytest
from main import GroceryApp

@pytest.fixture
def app():
    app = GroceryApp()
    app.root = app.build()
    yield app

def test_add_and_delete_product(tmp_path, app):
    # Setup a temporary CSV file
    csv_path = tmp_path / "inventory.csv"
    app.csv_path = str(csv_path)
    
    # Add a new product
    app.add_new_product("apple", "10", "5.5", "fresh apples")
    inventory_list = app.root.ids.screen_manager.get_screen('inventory').ids.inventory_list
    assert len(inventory_list.children) == 1
    item = inventory_list.children[0]
    assert item.ids.product_name.text == "Apple"
    assert item.ids.quantity.text == "10"
    assert item.ids.price.text == "5.5"
    assert item.ids.description.text == "fresh apples"
    
    # Delete the product
    app.delete_product(item)
    assert len(inventory_list.children) == 0

def test_update_product(tmp_path, app):
    csv_path = tmp_path / "inventory.csv"
    app.csv_path = str(csv_path)
    
    # Add a product
    app.add_new_product("banana", "20", "3.0", "ripe bananas")
    inventory_list = app.root.ids.screen_manager.get_screen('inventory').ids.inventory_list
    item = inventory_list.children[0]
    code = item.product_key
    
    # Update the product
    app.update_product(code, "banana", "25", "3.5", "fresh bananas")
    assert item.ids.quantity.text == "25"
    assert item.ids.price.text == "3.5"
    assert item.ids.description.text == "fresh bananas"
