# CampusCoin (EduCoin) 🎓🪙

**A Secure, IAM-Driven Blockchain Reward System for Educational Institutions.**

> *Focus: Identity Access Management (IAM), Cryptography, and Secure Software Design.*


---

## 📖 Project Overview
**CampusCoin** is a digital token system designed to gamify the academic experience. It replaces traditional paper certificates or manual tracking with a secure, transparent, and immutable blockchain ledger. Students earn "Coins" for achievements (attendance, top grades, volunteering) and can redeem them for academic perks.

## 🌟 Features
*   **Proof-of-Work (PoW):** Blocks must be "Mined" (solving a cryptographic puzzle) by the Admin, simulating a real Testnet.
*   **Network Simulation:** The system simulates Active Peers, Latency, and a transaction Mempool.
*   **Testnet Explorer:** Etherscan-style dashboard to view Hash Rate, Difficulty, and Block Height.


*   **Role-Based Access:** 
    *   **Admins (Faculty):** Can mint and award coins to students.
    *   **Students:** Can view their wallet balance, transaction history, and redeem rewards.
*   **Transparency:** Every transaction is recorded and verifiable.
*   **Internal Economy:** A closed-loop system safe for academic use (no financial regulations involved).

## 🛠️ Tech Stack
*   **Backend:** Python 3.x
*   **Web Framework:** Flask
*   **Database:** SQLite (for user profiles) + File-based Blockchain or Database-backed Blockchain
*   **Cryptography:** `hashlib` (SHA-256), `cryptography` (Encryption)
*   **IAM & Auth:** `Flask-Login` (Session Management), `PyJWT` (Tokens)
*   **Frontend:** HTML5, CSS3, JavaScript (Bootstrap/Tailwind)


## 📂 Project Structure
```
educoin/
├── app.py                 # Main Flask application entry point
├── blockchain.py          # Core blockchain logic (Block class, Chain class)
├── database.py            # SQLite database connection and models
├── requirements.txt       # Python dependencies
├── static/                # CSS, JS, Images
│   ├── css/
│   └── js/
├── templates/             # HTML Templates
│   ├── index.html         # Landing page
│   ├── dashboard.html     # Student dashboard
│   ├── admin.html         # Faculty dashboard
│   └── login.html         # Authentication page
└── README.md              # Project documentation
```

## 🚀 Getting Started

### Prerequisites
*   Python 3.8 or higher
*   pip (Python package manager)

### Installation
1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/educoin.git
    cd educoin
    ```

2.  **Create a Virtual Environment** (Recommended)
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Application**
    ```bash
    python app.py
    ```
    The app will typically run at `http://127.0.0.1:5000/`.

## 💡 How It Works (Methodology)
1.  **Genesis Block:** When the system starts, a "Genesis Block" (the first block) is created hardcoded into the chain.
2.  **Authentication (IAM):** User logs in; system issues a secure session token (JWT) based on their Role (Student/Faculty).
3.  **Authorization:** A Faculty member attempts to award coins. The system verifies their "Minter" privilege.
4.  **Proof-of-Work (Mining):** The Admin must "mine" the transaction. The system finds a `nonce` such that the block hash satisfies the network `Difficulty` (e.g., starts with "000").
5.  **Consensus:** The new block is validated and added to the immutable chain.


6.  **Ledger Update:** The student's balance is updated by calculating total incoming vs. outgoing transactions.


## 🔮 Future Enhancements
*   Add a QR Code scanner for easy attendance rewards.
*   Implement a "Marketplace" module for automated redemption.
*   Deploy on a cloud provider (Heroku/Render).

---
*Created for Final Year Project [Year]*
