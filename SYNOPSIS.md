MIT FIRST GRADE COLLEGE
Department of Computer Application
Manandavadi Road, Mysuru-08.

Project Synopsis on:
“CampusCoin: Decentralized Academic Reward System”

Submitted in partial fulfilment of the requirements for the award of degree in 

BACHELOR OF COMPUTER APPLICATION FROM
UNIVERSITY OF MYSORE, MYSURU.

Submitted by:
[Name(s) of Student(s)]
(Roll Number(s))
6th Semester, BCA ‘Section’ section.

Under the Supervision of:
[Guide Name]
[Guide Designation],
Department of Computer Application, 
MIT FGC, Manandavadi Road, Mysuru-08.

2025-26

Table of content                                           
Page No.

Problem Statement………………………………..………...
Objective of the Project…………………………..…………
Proposed Solution / Project Description……………………
Scope of the Project………………………….……………..
Tools / Technologies Used………………………………….
Methodology / Approach……………………………………
Expected Outcome……………………………….…………
Applications………………………………………………...
Advantages…….………………............................................
Conclusion…………………………………………………..


Problem Statement
Educational institutions currently lack a transparent, engaging, and secure method to reward student achievements beyond traditional grades. Existing reward systems, such as paper certificates or verbal recognition, are often manual, prone to loss, and lack immediate tangible value. There is no centralized, tamper-proof system to track extracurricular participation, good conduct, or attendance over the long term, leading to lower student motivation and engagement in campus activities.

Objective of the Project
The main objectives of this project are:
1. To develop a secure, blockchain-based web application ("CampusCoin") that digitizes academic rewards.
2. To implement a decentralized ledger system that ensures all reward transactions are transparent, immutable, and easily verifiable by faculty and students.
3. To create a role-based environment (Blockchain Centre/Admin, Lecturers, Students, Merchants) mimicking a real-world token economy.
4. To provide an engaging platform where students can view their accumulated "wealth" (credits) and redeem them for academic perks.

Proposed Solution / Project Description
The proposed solution is **CampusCoin**, a private blockchain application designed for the educational ecosystem.
- **User Interface:** A responsive web dashboard built with HTML/CSS (Flask Templates) that provides distinct views for Students, Lecturers, and Administrators. It allows real-time viewing of wallet balances and transaction history.
- **Token Economy:**
    - **Blockchain Centre (Admin):** Mints new coins and allocates budgets to Lecturers.
    - **Lecturers:** Award coins to students for specific achievements (assignments, attendance).
    - **Students:** Receive coins and can spend them at campus "Merchants" (e.g., canteen, library).
- **Blockchain Core:** The backend utilizes a custom Python blockchain implementation. It features SHA-256 hashing to link blocks, a Proof-of-Work (PoW) mechanism to simulate mining, and a peer-to-peer network simulation to demonstrate distributed consensus concepts.
- **Multi-Sig Approval Flow:** To prevent misuse, the system implements a strict approval workflow for coinage:
    1. **Minting:** Blockchain Centre mints coins to a Reserve.
    2. **Request:** Lecturer requests funds for specific students/events.
    3. **Academic Approval:** Principal signs off on the academic validity.
    4. **Financial Release:** Bank validates signatures and releases funds to students.
    5. **Spending:** Students spend coins at verified campus merchants.

Scope of the Project
- **In Scope:**
    - Development of the web portal with secure Login/Registration.
    - Implementation of Role-Based Access Control (RBAC).
    - Creation of the core Blockchain logic (Block, Chain, Transaction, Wallet).
    - Simulation of Mining and Proof-of-Work algorithms.
    - Development of Dashboards for sending and receiving coins.
- **Out of Scope:**
    - Use of real-world cryptocurrency value or exchanges (it is a closed testnet).
    - Mobile App development (web-based only).
    - Complex Smart Contract capabilities (simplified transaction logic is used).

Tools / Technologies Used
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap/Custom CSS.
- **Backend:** Python 3.x, Flask (Web Framework).
- **Database:** SQLite (for User Profiles), JSON/File-based storage (for the Blockchain ledger).
- **Cryptography:** `hashlib` (SHA-256 for integrity), `cryptography` library (for digital signatures/security).
- **Development Tools:** VS Code (IDE), Git (Version Control).

Methodology / Approach
The project follows an iterative development methodology:
1. **Requirement Analysis:** Defining the rules of the token economy (who can mint, who can spend).
2. **System Design:** Architecting the blockchain data structure (Linked List of Blocks) and Database Schema for user auth.
3. **Backend Implementation:** Developing the Python classes for `Blockchain`, `Transaction`, and `NetworkSimulator`.
4. **Web Integration:** connecting the Python logic to a Flask web server to create API endpoints and render HTML templates.
5. **Testing & Simulation:** Running scenarios where multiple users transact to verify the ledger's immutability and valid balance updates.

Expected Outcome
The successful completion of this project will result in a fully functional blockchain simulation. It will demonstrate how decentralized technologies can be applied to solve administrative problems like record-keeping. The output will include a "Block Explorer" interface where any transaction ever made on the campus network can be inspected and verified, providing proof of student achievements.

Applications
- **Student Gamification:** motivating students to attend classes and participate in events.
- **Verified Credentials:** Providing an immutable record of a student's extracurricular history.
- **Campus Commerce:** Enabling a cashless campus economy for canteens or stationaries.
- **Educational Tool:** Creating a hands-on learning platform for understanding Fintech and Blockchain.

Advantages
- **Immutability:** Once a reward is given and mined into a block, it cannot be deleted or altered by anyone.
- **Transparency:** The entire history of transactions is visible to authorized users, building trust.
- **Security:** Cryptographic hashing ensures data integrity against tampering.
- **Motivation:** Tangible digital assets create a psychological incentive for students to perform better.

Conclusion
CampusCoin successfully bridges the gap between advanced technology and educational administration. By gamifying the reward system using blockchain, it creates a more engaging and transparent academic environment. The project not only serves as a robust tool for record-keeping but also prepares students for the future of decentralized internet technologies (Web3).
