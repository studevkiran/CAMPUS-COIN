# 🎓 CampusCoin - Viva Voce Questions & Answers

**Project:** CampusCoin (Secure IAM-Integrated Blockchain Reward System)
**Focus:** Blockchain, Cyber Security, IAM, RBAC

---

## 🔹 Core Concept Questions

**Q1: What is the main purpose of your project?**
**Answer:** The purpose is to create a secure, transparent, and immutable reward system for students using blockchain technology. It replaces manual paper certificates with digital tokens ("CampusCoins") while demonstrating advanced security concepts like Role-Based Access Control (RBAC).

**Q2: Why use Blockchain? Why not a normal database?**
**Answer:** A normal database relies on a central administrator who can edit or delete records at will. Blockchain introduces **Immutability**. Once a "Block" (transaction) is added and hashed, it cannot be changed without invalidating the entire chain. This ensures trust and transparency in the grading/reward system.

**Q3: Is this a cryptocurrency like Bitcoin?**
**Answer:** No. Bitcoin is a public, decentralized currency with real monetary value. CampusCoin is a **Private (Permissioned) Blockchain** used only for internal academic rewards. It is a "Token System", not a financial currency.

---

## 🔹 Technical & Security Questions

**Q4: How have you implemented Security in this project?**
**Answer:** We used a "Security-First" approach:
1.  **IAM & RBAC:** We separated users into 'Admins' (Faculty) and 'Students'. Only Admins can write (mint) to the blockchain; Students have read-only access.
2.  **Hashing:** We use **SHA-256** to hash user passwords (via Bcrypt) and to link blockchain blocks.
3.  **Audit Logs:** Every critical action is logged in a separate SQL table for accountability.

**Q5: What is the hashing algorithm used, and why?**
**Answer:** We use **SHA-256 (Secure Hash Algorithm 256-bit)**. It is an industry-standard cryptographic hash function that is One-Way (cannot be reversed) and Collision-Resistant (two different inputs won't produce the same hash).

**Q6: What happens if I try to hack the database and increase my coins?**
**Answer:** 
1.  **Database Level:** You would need access to the production database file.
2.  **Blockchain Level:** even if you change the 'Coins' column in the User table, the **Blockchain Ledger** would not match. The Admin can run the 'Verify Chain' function, which recalculates all hashes. If data was tampered with, the hashes strictly wouldn't match, and the system would flag the data as "COMPROMISED".

**Q7: How are passwords stored?**
**Answer:** We do NOT store plain-text passwords. We use **Bcrypt**, which adds a random "Salt" to each password before hashing it. This prevents Rainbow Table attacks.

---

## 🔹 Project Workflow Questions

**Q8: Explain the flow of a transaction.**
**Answer:**
1.  Faculty logs in (authenticated via Admin Role).
2.  Faculty enters Student ID and Amount.
3.  System creates a Transaction Record.
4.  System calculates the Hash of the previous block.
5.  System combines Previous Hash + Timestamp + Transaction Data -> Creates New Hash.
6.  New Block is appended to the Chain.
7.  Student Balance is updated.

**Q9: What tools did you use?**
**Answer:**
*   **Backend:** Python & Flask
*   **Database:** SQLite (SQLAlchemy)
*   **Security:** Werkzeug (Bcrypt), Hashlib
*   **Frontend:** HTML5, Tailwind CSS

---

*Tip: Be confident. If they ask something you don't know, say "That wasn't in the current scope, but in a future version, I would implement X."*
