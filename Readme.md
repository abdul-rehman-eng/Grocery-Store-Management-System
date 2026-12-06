# 🛒 Grocery Store Management System

A desktop-based Grocery Store Management System developed using **Python, Kivy, and KivyMD**. This application helps grocery store administrators manage inventory, process customer bills, monitor sales, and explore product recommendations through a simple graphical interface.

## 📌 Features

- **User Authentication:** Login screen with username and password validation.
- **Inventory Management:** Add, update, delete, and view grocery products.
- **Billing System:** Select products, manage quantities, calculate totals, and apply discounts.
- **Invoice Generation:** Generate customer invoices and record sales.
- **Store Assistant Chatbot:** Provides predefined responses to inventory and sales-related queries.
- **Product Recommendations:** Identifies frequently purchased product combinations using historical sales records.
- **CSV Data Storage:** Stores inventory and sales information in CSV files.
- **Graphical User Interface:** Built with Kivy and KivyMD.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Kivy | Desktop GUI framework |
| KivyMD | Material Design interface components |
| CSV | Inventory and sales data storage |
| Pytest | Application testing |

## 📂 Project Structure

```text
Grocery-Store-Management-System/
│
├── main.py
├── signin.py
├── main.kv
├── signin.kv
│
├── kv_files/
│   ├── main.kv
│   ├── navigation.kv
│   ├── inventory.kv
│   ├── billing.kv
│   ├── chatbot.kv
│   └── recommendation.kv
│
├── inventory.csv
├── selling.csv
│
├── tests/
│   └── test_inventory.py
│
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/Grocery-Store-Management-System.git
```

### 2. Navigate to the project directory

```bash
cd Grocery-Store-Management-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python main.py
```

## 🔐 Demo Login Credentials

The original application currently uses hardcoded demo credentials:

| Field | Value |
|---|---|
| Username | admin |
| Password | admin |

**Note:** These are development/demo credentials, not secure production authentication. Change the authentication implementation before using the application in a real store.

## 🧪 Running Tests

Run the test suite using:

```bash
pytest
```

## 💾 Data Storage

The application uses CSV files for local data storage:

- `inventory.csv` – Stores product codes, names, quantities, prices, and descriptions.
- `selling.csv` – Stores sales dates, product names, and quantities sold.

No external database server is required.

## 🚀 Future Improvements

- Secure authentication and password hashing.
- Database integration using SQLite or MySQL.
- Sales analytics and graphical reports.
- Export invoices to PDF.
- Improved error handling and input validation.
- More advanced product recommendation algorithms.
- Automated testing for billing and sales operations.

## 👨‍💻 Author

**Abdul-Rehman**

GitHub: [Your GitHub Profile](https://github.com/abdul-rehman-eng)


This project is available under the MIT License. See the `LICENSE` file for details.
