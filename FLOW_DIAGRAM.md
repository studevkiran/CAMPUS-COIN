# Project Flow Diagram

```mermaid
sequenceDiagram
    participant Student
    participant AuthSystem as IAM / Auth
    participant Admin as Faculty (Admin)
    participant App as Flask Backend
    participant DB as SQLite DB
    participant Chain as Blockchain Ledger

    Note over Student, Chain: Registration Phase
    Student->>AuthSystem: Register(Username, Password, Role='Student')
    AuthSystem->>DB: Store Hashed Password (Bcrypt)
    Admin->>AuthSystem: Register(Username, Password, Role='Admin')
    AuthSystem->>DB: Store Hashed Password (Bcrypt)

    Note over Student, Chain: Reward Phase
    Admin->>AuthSystem: Login()
    AuthSystem->>DB: Verify Credentials
    AuthSystem-->>Admin: Grant Session (Role='Admin')
    
    Admin->>App: Request Mint 50 Coins -> Student
    App->>AuthSystem: Check Role == 'Admin'?
    AuthSystem-->>App: YES
    
    App->>DB: Update Student.coins += 50
    App->>Chain: Create Block(PreviousHash, Data={To:Student, Amt:50})
    Chain->>Chain: Calculate SHA-256 Hash
    Chain-->>App: Block Added
    App->>DB: Insert AuditLog('MINT_COINS')
    
    App-->>Admin: Success Message

    Note over Student, Chain: Verification Phase
    Student->>AuthSystem: Login()
    AuthSystem-->>Student: Grant Session (Role='Student')
    Student->>App: View Dashboard
    App->>DB: Fetch Balance
    App->>Chain: Fetch History
    App-->>Student: Display 50 CC & Transaction History
```

## Multi-Sig Approval Flow

```mermaid
sequenceDiagram
    participant Bank as Blockchain Centre (Finance)
    participant Reserve as Reserve Contract
    participant Lecturer
    participant Principal as Academic Authority
    participant Student
    participant Merchant

    Note over Bank, Reserve: Step 1: Minting Phase
    Bank->>Reserve: Mint 10,000 EduCoins (Event Pool)
    
    Note over Lecturer, Principal: Step 2: Request Phase
    Lecturer->>Principal: Request 500 Coins (Reason: "Hackathon Winners")
    
    Note over Principal, Bank: Step 3: Academic Approval
    Principal->>Bank: Approve Request (Sign Transaction)
    
    Note over Bank, Student: Step 4: Financial Release
    Bank->>Reserve: Validate Approvals & Release Funds
    Reserve->>Student: Transfer 100 Coins (x5 Students)
    
    Note over Student, Merchant: Step 5: Spending Phase
    Student->>Merchant: Pay 10 Coins (Canteen/ Stationary)
    Merchant->>Bank: Request Settlement (Fiat Conversion)
    Bank->>Bank: Burn/Pool Returned Coins
```
