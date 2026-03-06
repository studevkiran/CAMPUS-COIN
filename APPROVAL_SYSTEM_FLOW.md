# Coin Request & Competition Approval System - Visual Flow

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        CampusCoin Platform                              │
│                                                                         │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐        │
│  │   Lecturer   │      │     Bank     │      │   Student    │        │
│  │  Dashboard   │      │  Dashboard   │      │  Dashboard   │        │
│  └──────┬───────┘      └──────┬───────┘      └──────┬───────┘        │
│         │                     │                     │                  │
│         │                     │                     │                  │
│  ┌──────▼───────┐      ┌──────▼───────┐      ┌──────▼───────┐        │
│  │   Request    │      │    Bank      │      │  NFT Badge   │        │
│  │   Center     │      │  Approvals   │      │  Collection  │        │
│  └──────────────┘      └──────────────┘      └──────────────┘        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## Coin Request Flow

```
┌─────────────┐
│  LECTURER   │
└──────┬──────┘
       │
       │ 1. Navigate to Request Center
       │    (/request-center)
       │
       ▼
┌─────────────────────────┐
│  Request Coins Form     │
│  - Amount: 500 MET      │
│  - Type: REWARD         │
│  - Purpose: Hackathon   │
└──────┬──────────────────┘
       │
       │ 2. Submit Request
       │    POST /request-coins
       │
       ▼
┌─────────────────────────┐
│    CoinRequest Model    │
│  status: PENDING        │
│  amount: 500            │
│  coins_remaining: 0     │
└──────┬──────────────────┘
       │
       │ 3. Bank Reviews
       │
       ▼
┌──────────────────────────┐
│  BANK APPROVALS PAGE     │
│  (/bank-approvals)       │
│                          │
│  [Approve] [Reject]      │
└──────┬───────────────────┘
       │
       ├─── APPROVE ───┐              ┌─── REJECT ────┐
       │               │              │               │
       ▼               │              ▼               │
┌─────────────────┐    │    ┌─────────────────────┐  │
│ Update Status:  │    │    │ Update Status:      │  │
│ - APPROVED      │    │    │ - REJECTED          │  │
│ - coins_remain  │    │    │ - approval_notes    │  │
│   ing = 500     │    │    │   = "Reason..."     │  │
│ - approved_by   │    │    └─────────────────────┘  │
│ - approved_at   │    │                              │
└────────┬────────┘    │                              │
         │             │                              │
         │ 4. Create   │                              │
         │    AuditLog │                              │
         │             │                              │
         ▼             │                              │
┌─────────────────────────┐                           │
│  Coins Available for    │                           │
│  Competition Rewards    │                           │
└─────────────────────────┘                           │
                                                      │
                          ┌───────────────────────────┘
                          │
                          ▼
                  ┌─────────────────┐
                  │  No Coins       │
                  │  Allocated      │
                  └─────────────────┘
```

## Competition Creation & Approval Flow

```
┌─────────────┐
│  LECTURER   │
└──────┬──────┘
       │
       │ 1. Create Competition
       │    (/competition/create)
       │
       ▼
┌──────────────────────────────┐
│  Competition Form            │
│  - Name: Winter Hackathon    │
│  - Type: Technical           │
│  - Dates: Mar 15-16          │
│  - Coin Pool: 300 MET        │
│  - 1st Place: 150 MET        │
│  - 2nd Place: 100 MET        │
│  - 3rd Place: 50 MET         │
└──────┬───────────────────────┘
       │
       │ 2. Submit
       │    POST /competition/create
       │
       ▼
┌──────────────────────────────┐
│  Competition Model           │
│  status: PENDING             │
│  approval_status: PENDING    │
│  coin_pool: 300              │
└──────┬───────────────────────┘
       │
       │ 3. Bank Reviews
       │
       ▼
┌──────────────────────────────┐
│  BANK APPROVALS PAGE         │
│  Pending Competitions:       │
│  - Winter Hackathon          │
│    Rewards: 300 MET total    │
│    [Approve] [Reject]        │
└──────┬───────────────────────┘
       │
       ├─── APPROVE ───┐              ┌─── REJECT ────┐
       │               │              │               │
       ▼               │              ▼               │
┌─────────────────┐    │    ┌─────────────────────┐  │
│ Update:         │    │    │ Update:             │  │
│ - status:       │    │    │ - status:           │  │
│   ACTIVE        │    │    │   CANCELLED         │  │
│ - approval      │    │    │ - approval_status:  │  │
│   _status:      │    │    │   REJECTED          │  │
│   APPROVED      │    │    └─────────────────────┘  │
└────────┬────────┘    │                              │
         │             │                              │
         │ 4. Visible  │                              │
         │    to all   │                              │
         │             │                              │
         ▼             │                              │
┌─────────────────────────┐                           │
│  Competition Active     │                           │
│  Ready to Award NFTs    │                           │
└─────────────────────────┘                           │
                                                      │
                          ┌───────────────────────────┘
                          │
                          ▼
                  ┌─────────────────┐
                  │  Competition    │
                  │  Not Visible    │
                  └─────────────────┘
```

## NFT Award & Coin Distribution Flow

```
┌─────────────┐
│  LECTURER   │
└──────┬──────┘
       │
       │ 1. Navigate to Competition
       │    Click "Award Winners"
       │
       ▼
┌──────────────────────────────┐
│  Award NFT Form              │
│  - Select Student            │
│  - Achievement Type:         │
│    [First Place]             │
└──────┬───────────────────────┘
       │
       │ 2. Submit
       │    POST /competition/<id>/award
       │
       ▼
┌──────────────────────────────┐
│  Validation Checks           │
│  ✓ Competition ACTIVE?       │
│  ✓ coin_pool >= reward?      │
│  ✓ Student exists?           │
└──────┬───────────────────────┘
       │
       │ All checks pass
       │
       ▼
┌──────────────────────────────┐
│  BLOCKCHAIN OPERATIONS       │
│                              │
│  1. Mint NFT Certificate     │
│     - competition_id         │
│     - owner_id (student)     │
│     - achievement_type       │
│     - issued_at              │
│                              │
│  2. Create Transaction       │
│     - from: lecturer         │
│     - to: student            │
│     - amount: 150 MET        │
│     - type: REWARD           │
│                              │
│  3. Mine Block               │
│     - Add to blockchain      │
│     - Calculate hash         │
└──────┬───────────────────────┘
       │
       │ Success
       │
       ├──────────────────┬──────────────────┬────────────────┐
       │                  │                  │                │
       ▼                  ▼                  ▼                ▼
┌────────────┐   ┌────────────┐   ┌────────────┐   ┌────────────┐
│   NFT      │   │ Competition│   │  Student   │   │ AuditLog   │
│   Model    │   │   Model    │   │   Model    │   │   Entry    │
│            │   │            │   │            │   │            │
│ owner_id   │   │ coin_pool  │   │ wallet     │   │ action:    │
│ = student  │   │ = 150      │   │ _balance   │   │ AWARD_NFT  │
│            │   │ (300-150)  │   │ += 150     │   │            │
└────────────┘   └────────────┘   └────────────┘   └────────────┘
                                         │
                                         │ 4. Student sees
                                         │
                                         ▼
                                  ┌──────────────────┐
                                  │ Student Dashboard│
                                  │ - NFT Badge      │
                                  │ - +150 MET       │
                                  │ - Transaction Log│
                                  └──────────────────┘
```

## Database Relationships

```
┌──────────────────┐
│      User        │
│  (Lecturer)      │
└────┬─────────────┘
     │ 1:N
     │ (requester)
     │
     ▼
┌──────────────────┐         ┌──────────────────┐
│   CoinRequest    │         │      User        │
│                  │  N:1    │   (Bank/Admin)   │
│ requester_id ────┼────┐    │                  │
│ approved_by  ────┼────┴───▶│ id               │
│ amount           │         └──────────────────┘
│ coins_remaining  │
│ status           │
└──────────────────┘


┌──────────────────┐
│      User        │
│  (Lecturer)      │
└────┬─────────────┘
     │ 1:N
     │ (creator)
     │
     ▼
┌──────────────────┐         ┌──────────────────┐
│   Competition    │         │      User        │
│                  │  N:1    │   (Bank/Admin)   │
│ created_by   ────┼────┐    │                  │
│ approved_by  ────┼────┴───▶│ id               │
│ coin_pool        │         └──────────────────┘
│ approval_status  │
└────┬─────────────┘
     │ 1:N
     │
     ▼
┌──────────────────┐         ┌──────────────────┐
│       NFT        │         │      User        │
│                  │  N:1    │   (Student)      │
│ competition_id   │  ┌─────▶│                  │
│ owner_id     ────┼──┘      │ id               │
│ achievement_type │         │ wallet_balance   │
│ issued_at        │         └──────────────────┘
└──────────────────┘
```

## Status State Machine

### CoinRequest States
```
   ┌─────────┐
   │ CREATED │
   └────┬────┘
        │
        ▼
   ┌─────────┐       Approve        ┌──────────┐
   │ PENDING ├──────────────────────▶│ APPROVED │
   └────┬────┘                       └──────────┘
        │                                  │
        │ Reject                           │ Use for rewards
        │                                  │
        ▼                                  ▼
   ┌─────────┐                       ┌──────────┐
   │REJECTED │                       │ DEPLETED │
   └─────────┘                       │(remaining│
                                     │  = 0)    │
                                     └──────────┘
```

### Competition States
```
   ┌─────────┐
   │ CREATED │
   └────┬────┘
        │
        ▼
   ┌─────────┐       Approve        ┌────────┐
   │ PENDING ├──────────────────────▶│ ACTIVE │
   └────┬────┘                       └───┬────┘
        │                                │
        │ Reject                         │ End date reached
        │                                │
        ▼                                ▼
   ┌───────────┐                    ┌───────────┐
   │ CANCELLED │                    │ COMPLETED │
   └───────────┘                    └───────────┘
```

## Route Map

```
                        ┌────────────────────────────────┐
                        │     Flask Application          │
                        │      (app.py)                  │
                        └───────────┬────────────────────┘
                                    │
                ┌───────────────────┼───────────────────┐
                │                   │                   │
                ▼                   ▼                   ▼
        ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
        │  LECTURER    │    │     BANK     │    │   STUDENT    │
        │   ROUTES     │    │    ROUTES    │    │   ROUTES     │
        └──────┬───────┘    └──────┬───────┘    └──────┬───────┘
               │                   │                   │
               │                   │                   │
    GET /request-center    GET /bank-approvals   GET /nfts
    GET /request-coins     POST /approve-coin    GET /nfts/<id>
    POST /request-coins        -request/<id>     
    POST /competition      POST /approve-        
        /create                competition/<id>  
    POST /competition/     GET /bank-dashboard
        <id>/award         POST /mint-coins
                           POST /approve-user
```

## UI Component Tree

```
bank_dashboard.html
├── Header (Blockchain Centre)
├── MET Token Card
├── Menu Bar
│   ├── [Dashboard]
│   ├── [Mint Coins]
│   ├── [Approvals] ← NEW
│   ├── [Reward Requests]
│   ├── [Settlement Requests]
│   └── [Manage Accounts]
│
└── Content Area
    └── Approvals Tab
        ├── Workflow Overview Cards
        │   ├── Coin Requests Card
        │   ├── Competitions Card
        │   └── Workflow Card
        └── [View Full Approval Dashboard] Button
            │
            └──▶ bank_approvals.html
                ├── Stats Cards (4)
                ├── Pending Coin Requests
                │   └── For each request:
                │       ├── Amount & Type
                │       ├── Requester Info
                │       ├── Purpose Box
                │       ├── Notes Textarea
                │       └── [Approve] [Reject]
                └── Pending Competitions
                    └── For each competition:
                        ├── Name & Type
                        ├── Creator Info
                        ├── Coin Rewards Breakdown
                        ├── Notes Textarea
                        └── [Approve] [Reject]

lecturer_dashboard.html
├── Header
├── Tabs
│   └── Competitions & NFTs Tab
│       ├── Quick Actions (3 cards)
│       │   ├── [Request Center] ← NEW
│       │   ├── [Create Competition]
│       │   └── [View All Competitions]
│       │
│       └── Workflow Info Panel
│
└── Request Center Link
    │
    └──▶ request_center.html
        ├── Header
        ├── Quick Actions
        │   ├── [Request Coins] Button
        │   └── [Create Competition] Button
        ├── My Coin Requests Section
        │   └── For each request:
        │       ├── Amount & Status Badge
        │       ├── Type & Purpose
        │       └── Timestamp
        └── My Competitions Section
            └── For each competition:
                ├── Name & Status
                ├── Dates
                └── [Award Winners] (if approved)
```

## Timeline View

```
Day 1: Setup
├── [Lecturer] Request 500 MET
│   └── Status: PENDING
│
Day 2: Approval Phase
├── [Bank] Reviews request
│   ├── Option A: Approve
│   │   └── Status: APPROVED
│   │       └── coins_remaining: 500
│   │
│   └── Option B: Reject
│       └── Status: REJECTED
│
Day 3: Competition Creation
├── [Lecturer] Create "Hackathon 2026"
│   ├── coin_pool: 300
│   └── Status: PENDING
│
Day 4: Competition Approval
├── [Bank] Reviews competition
│   ├── Option A: Approve
│   │   └── Status: ACTIVE
│   │
│   └── Option B: Reject
│       └── Status: CANCELLED
│
Day 5-6: Competition Runs
│
Day 7: Award Ceremony
├── [Lecturer] Awards NFTs + Coins
│   ├── Student A: 1st Place → 150 MET
│   ├── Student B: 2nd Place → 100 MET
│   └── Student C: 3rd Place → 50 MET
│
│   └── Competition coin_pool: 300 → 0
│
Day 8: Students Enjoy Rewards
└── [Students] View NFTs & Spend Coins
```

## Error Handling Flow

```
         ┌──────────────┐
         │ User Action  │
         └──────┬───────┘
                │
                ▼
         ┌──────────────┐
         │ Validation   │
         └──────┬───────┘
                │
       ┌────────┴────────┐
       │                 │
       ▼                 ▼
┌─────────────┐   ┌─────────────┐
│   VALID     │   │  INVALID    │
└──────┬──────┘   └──────┬──────┘
       │                 │
       │                 ▼
       │          ┌─────────────────┐
       │          │ Flash Error     │
       │          │ Message         │
       │          └──────┬──────────┘
       │                 │
       │                 ▼
       │          ┌─────────────────┐
       │          │ Return to Form  │
       │          │ (with data)     │
       │          └─────────────────┘
       │
       ▼
┌─────────────┐
│ Try DB      │
│ Operation   │
└──────┬──────┘
       │
       ├────── Success ──────┐
       │                     │
       │ Exception           ▼
       ▼              ┌──────────────┐
┌─────────────┐      │ Commit DB    │
│ Rollback    │      │ Flash Success│
│ Flash Error │      │ Redirect     │
│ Redirect    │      └──────────────┘
└─────────────┘
```

---

**Legend:**
- `┌─┐` Box/Component
- `│` Vertical line
- `├─┤` Branch
- `▼` Flow direction
- `─┬─` Connection point
