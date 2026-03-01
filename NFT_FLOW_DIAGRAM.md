# 🎯 NFT Certificate System Flow Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    NFT CERTIFICATE SYSTEM                        │
└─────────────────────────────────────────────────────────────────┘

┌───────────────┐         ┌───────────────┐         ┌──────────────┐
│   LECTURER    │         │     ADMIN     │         │   STUDENT    │
│   /FACULTY    │         │  (Bank Role)  │         │              │
└───────┬───────┘         └───────┬───────┘         └──────┬───────┘
        │                         │                        │
        │                         │                        │
        ▼                         ▼                        ▼
┌───────────────────────────────────────────────────────────────────┐
│                     USER DASHBOARDS                               │
├───────────────────────────────────────────────────────────────────┤
│  Lecturer Dashboard      │  Admin Dashboard     │  Student Dash   │
│  - Create Competitions   │  - Full Access       │  - View NFTs    │
│  - Award NFTs            │  - Manage System     │  - Browse Comps │
│  - View History          │  - Award NFTs        │  - Assets Modal │
└───────┬──────────────────┴──────┬───────────────┴────────┬────────┘
        │                         │                         │
        ▼                         ▼                         ▼
┌───────────────────────────────────────────────────────────────────┐
│                    COMPETITION MANAGEMENT                         │
├───────────────────────────────────────────────────────────────────┤
│  📝 Create Competition → 🎯 Active Competitions → ✅ Completed    │
│                                                                   │
│  Fields:                                                          │
│  - Name                    - Description                          │
│  - Type (tech/sports...)   - Start/End Date                      │
│  - Max Winners             - Status                              │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────┐
│                      NFT MINTING PROCESS                          │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  1. Select Student          👨‍🎓                                    │
│  2. Choose Achievement      🥇 🥈 🥉 🏆 🎖️                          │
│  3. Generate Token ID       NFT-XXXXXXXXXXXXXXXX                 │
│  4. Set Rarity             LEGENDARY/RARE/COMMON                 │
│  5. Mint to Blockchain     ⛓️                                     │
│  6. Award to Student        ✅                                     │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────┐
│                         BLOCKCHAIN LAYER                          │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Transaction: {                                                   │
│    "type": "NFT_MINT",                                           │
│    "token_id": "NFT-ABC123...",                                  │
│    "owner": "StudentJohn",                                       │
│    "title": "First Place - Hackathon 2026",                     │
│    "minted_by": "DrChandrajit",                                  │
│    "timestamp": 1234567890                                       │
│  }                                                               │
│                                                                   │
│  Block Mined → Hash Generated → Immutable Record ⛓️              │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────┐
│                        DATABASE STORAGE                           │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  📊 Competition Table          📊 NFT Table                       │
│  - id, name, description       - id, token_id                    │
│  - competition_type            - owner_id                        │
│  - start_date, end_date        - competition_id                  │
│  - max_winners                 - title, description              │
│  - created_by, status          - achievement_type                │
│                                - rarity                           │
│                                - blockchain_hash                  │
│                                - minted_at, minted_by             │
│                                                                   │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────┐
│                       STUDENT EXPERIENCE                          │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Dashboard → Click "Assets" → View NFT Collection                │
│                                                                   │
│  ┌─────────────────────────────────────────────────┐            │
│  │  ✨ LEGENDARY                            🥇       │            │
│  │  ┌──────────────────────────────────────┐       │            │
│  │  │  [Certificate Gradient Background]    │       │            │
│  │  │         💎 Certificate Icon            │       │            │
│  │  └──────────────────────────────────────┘       │            │
│  │  First Place - Annual Hackathon 2026            │            │
│  │  Token: NFT-ABC123...                           │            │
│  │  Minted: 01 Mar 2026                            │            │
│  │  ✅ Verified on Blockchain                       │            │
│  └─────────────────────────────────────────────────┘            │
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

```
CREATE COMPETITION FLOW:
┌────────────┐     ┌────────────┐     ┌────────────┐     ┌────────────┐
│  Lecturer  │────▶│  Fill Form │────▶│   Submit   │────▶│Competition │
│   Logs In  │     │   Details  │     │  Creation  │     │   Created  │
└────────────┘     └────────────┘     └────────────┘     └────────────┘

AWARD NFT FLOW:
┌────────────┐     ┌────────────┐     ┌────────────┐     ┌────────────┐
│   Select   │────▶│   Choose   │────▶│  Generate  │────▶│   Mint to  │
│  Student   │     │Achievement │     │  Token ID  │     │ Blockchain │
└────────────┘     └────────────┘     └────────────┘     └──────┬─────┘
                                                                 │
                                                                 ▼
┌────────────┐     ┌────────────┐     ┌────────────┐     ┌────────────┐
│  Student   │◀────│   Store    │◀────│   Create   │◀────│   Award    │
│   Views    │     │  Database  │     │  NFT Record│     │   to User  │
└────────────┘     └────────────┘     └────────────┘     └────────────┘

STUDENT VIEW FLOW:
┌────────────┐     ┌────────────┐     ┌────────────┐     ┌────────────┐
│  Student   │────▶│   Click    │────▶│   Assets   │────▶│    View    │
│  Dashboard │     │   Assets   │     │   Modal    │     │    NFTs    │
└────────────┘     └────────────┘     └────────────┘     └────────────┘
```

---

## Rarity Distribution

```
                    NFT RARITY PYRAMID
                           
                          ✨ LEGENDARY
                         (First Place)
                    ┌───────────────────┐
                    │    🥇 Gold        │
                    │   Most Rare       │
                    └───────────────────┘
                            ▲
                            │
                    ┌───────┴───────────────┐
                    │   💎 RARE              │
                    │  🥈 Silver  🥉 Bronze  │
                    │  2nd & 3rd Place       │
                    └────────────────────────┘
                            ▲
                            │
                ┌───────────┴────────────────────┐
                │      🎖️ COMMON                 │
                │    Participation Certificates  │
                │     Anyone Can Earn            │
                └────────────────────────────────┘
```

---

## System Components

```
┌──────────────────────────────────────────────────────────────┐
│                     FULL SYSTEM STACK                         │
└──────────────────────────────────────────────────────────────┘

┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│   FRONTEND     │  │   BACKEND      │  │   DATABASE     │
├────────────────┤  ├────────────────┤  ├────────────────┤
│ - dashboard    │  │ - Flask Routes │  │ - Competition  │
│ - competitions │  │ - NFT Minting  │  │ - NFT          │
│ - award_nft    │  │ - Blockchain   │  │ - User         │
│ - lecturer     │  │   Integration  │  │ - Audit Log    │
└────────────────┘  └────────────────┘  └────────────────┘
        │                   │                    │
        └───────────────────┴────────────────────┘
                            │
                            ▼
                ┌────────────────────────┐
                │   BLOCKCHAIN LAYER     │
                │  Immutable NFT Records │
                └────────────────────────┘
```

---

## Achievement Types

```
┌─────────────────────────────────────────────────────────────┐
│                  ACHIEVEMENT CATALOG                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  🥇 First Place       → LEGENDARY  → Gold Border            │
│  🥈 Second Place      → RARE       → Purple Border          │
│  🥉 Third Place       → RARE       → Purple Border          │
│  🏆 Winner            → RARE       → Purple Border          │
│  🎖️ Participation     → COMMON     → Gray Border            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
educoin/
├── app.py                          # NFT routes added
├── models.py                       # Competition & NFT models
├── migrate_nft_tables.py          # Migration script
│
├── templates/
│   ├── dashboard.html             # Updated with NFT display
│   ├── lecturer_dashboard.html    # Added Competitions tab
│   ├── competitions.html          # NEW: List competitions
│   ├── create_competition.html    # NEW: Create form
│   └── award_nft.html             # NEW: Award interface
│
└── docs/
    ├── NFT_CERTIFICATE_SYSTEM.md  # Full documentation
    ├── NFT_QUICKSTART.md          # Quick start guide
    └── NFT_FLOW_DIAGRAM.md        # This file
```

---

## Security Model

```
┌─────────────────────────────────────────────────────────────┐
│                     ACCESS CONTROL                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  👨‍🏫 LECTURER                                                │
│  ✅ Create Competitions                                      │
│  ✅ Award NFTs                                               │
│  ✅ View All Competitions                                    │
│  ❌ Cannot delete NFTs (immutable)                           │
│                                                              │
│  👨‍💼 ADMIN (Bank)                                            │
│  ✅ All Lecturer Permissions                                 │
│  ✅ System-wide Management                                   │
│  ✅ View All NFTs                                            │
│                                                              │
│  👨‍🎓 STUDENT                                                 │
│  ✅ View Own NFTs                                            │
│  ✅ Browse Competitions                                      │
│  ❌ Cannot create competitions                               │
│  ❌ Cannot award NFTs                                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Blockchain Integration

```
NFT MINTING TRANSACTION:

┌─────────────────────────────────────────┐
│  Transaction Block                       │
├─────────────────────────────────────────┤
│  Type: NFT_MINT                         │
│  Token: NFT-1A2B3C4D5E6F7G8H            │
│  Owner: StudentJohn                     │
│  Competition: Annual Hackathon 2026     │
│  Minted By: DrChandrajit                │
│  Timestamp: 1709255400                  │
│  Previous Hash: 000abc123...            │
│  Current Hash: 000def456...             │
└─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│  Proof of Work Mining                   │
│  Difficulty: 3                          │
│  Nonce: 12847                           │
│  Block Mined ✓                          │
└─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│  Added to Blockchain                    │
│  Immutable Record Created               │
│  NFT Ownership Verified                 │
└─────────────────────────────────────────┘
```

---

**Visual Guide Created**: March 1, 2026  
**System Status**: ✅ Fully Operational
