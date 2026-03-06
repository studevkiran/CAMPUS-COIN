# Coin Request & Competition Approval System - Implementation Summary

## 🎯 What Was Built

A comprehensive request and approval system where:
- **Lecturers** can request coins from the bank/blockchain
- **Bank** approves/rejects coin requests and competitions
- Approved coins can **only be used for student rewards** (not merchant payments)
- **Competitions** require bank approval before activation
- Winners receive both **NFT certificates** and **coin rewards** automatically

## 📁 Files Created/Modified

### New Files Created (5)
1. **templates/bank_approvals.html** - Bank approval dashboard
2. **templates/request_center.html** - Lecturer request management
3. **templates/request_coins.html** - Coin request form
4. **migrate_approval_system.py** - Database migration script
5. **APPROVAL_SYSTEM_TESTING.md** - Testing guide

### Files Modified (5)
1. **models.py**
   - Lines 115-140: Enhanced Competition model with approval & coin reward fields
   - Lines 159-180: NEW CoinRequest model

2. **app.py**
   - Added 5 new routes (~200 lines):
     - `/request-center` (GET) - Lecturer dashboard
     - `/request-coins` (GET/POST) - Submit coin request
     - `/bank-approvals` (GET) - Bank approval page
     - `/approve-coin-request/<id>` (POST) - Approve/reject coin request
     - `/approve-competition/<id>` (POST) - Approve/reject competition
   - Modified `create_competition()` - Now creates with PENDING status
   - Modified `award_nft()` - Awards coins to students, deducts from pool

3. **templates/create_competition.html**
   - Added Coin Rewards section with 5 input fields:
     - coin_pool (total available)
     - coin_reward_first/second/third
     - coin_reward_participation
   - Updated info panel

4. **templates/lecturer_dashboard.html**
   - Replaced 2-card layout with 3-card layout
   - Added "Request Center" card (yellow gradient)
   - Updated workflow info

5. **templates/bank_dashboard.html**
   - Added "Approvals" tab to menu bar
   - Added tab content explaining approval workflow
   - Link to full approval dashboard

## 🗄️ Database Changes

### New Table: `coin_request`
```sql
- id (Primary Key)
- requester_id (FK to user)
- amount (Integer)
- purpose (Text)
- request_type (VARCHAR: REWARD/EVENT/OTHER)
- status (VARCHAR: PENDING/APPROVED/REJECTED)
- requested_at (Timestamp)
- approved_by (FK to user, nullable)
- approved_at (Timestamp, nullable)
- approval_notes (Text, nullable)
- coins_used (Integer, default 0)
- coins_remaining (Integer, default 0)
```

### Modified Table: `competition`
**Added 9 columns:**
```sql
- approval_status (VARCHAR, default 'PENDING')
- approved_by (FK to user, nullable)
- approved_at (Timestamp, nullable)
- approval_notes (Text, nullable)
- coin_pool (Integer, default 0)
- coin_reward_first (Integer, default 0)
- coin_reward_second (Integer, default 0)
- coin_reward_third (Integer, default 0)
- coin_reward_participation (Integer, default 0)
```

## 🔄 Workflow

### 1. Coin Request Flow
```
Lecturer → Request Center → Request Coins (amount, purpose, type)
   ↓
Submit → Status: PENDING
   ↓
Bank → Bank Approvals → Review request
   ↓
Approve → Status: APPROVED, coins_remaining = amount
   OR
Reject → Status: REJECTED, approval_notes saved
   ↓
Lecturer → Uses approved coins for competition rewards
```

### 2. Competition Creation Flow
```
Lecturer → Create Competition Form
   ↓
Fill details + coin rewards (optional)
   ↓
Submit → Status: PENDING, approval_status: PENDING
   ↓
Bank → Bank Approvals → Review competition
   ↓
Approve → Status: ACTIVE, approval_status: APPROVED
   OR
Reject → Status: CANCELLED, approval_status: REJECTED
   ↓
Lecturer → Award NFTs + Coins to Winners
   ↓
Student receives:
  - NFT certificate (blockchain)
  - Coin reward (from competition.coin_pool)
  - Competition.coin_pool decremented
```

### 3. Award Distribution Flow
```
Lecturer → Award NFT (selects student, achievement type)
   ↓
System checks:
  - Is competition ACTIVE?
  - Is coin_pool sufficient?
  - Is achievement_type valid?
   ↓
If valid:
  - Mint NFT on blockchain
  - Transfer coins (if achievement has reward)
  - Deduct from competition.coin_pool
  - Create blockchain transaction
  - Log in audit_log
   ↓
Student sees:
  - NFT badge in collection
  - Increased wallet balance
  - Transaction in payment history
```

## 🎨 UI Features

### Lecturer Request Center (`/request-center`)
- **Quick Actions Cards:**
  - Request Coins (yellow gradient)
  - Create Competition (purple)
- **My Coin Requests Section:**
  - Amount, status badge (PENDING/APPROVED/REJECTED)
  - Request type, purpose
  - Timestamp
- **My Competitions Section:**
  - Competition name, status
  - Award Winners button (if approved)

### Bank Approvals Dashboard (`/bank-approvals`)
- **Stats Overview:**
  - Pending coin requests count
  - Pending competitions count
  - Approved/Rejected today
- **Pending Coin Requests:**
  - Amount, type badge
  - Requester info
  - Purpose in collapsible box
  - Notes textarea
  - Approve/Reject buttons (green/red)
- **Pending Competitions:**
  - Competition details
  - Coin reward breakdown
  - Approve/Reject buttons

### Status Badge Colors
- 🟡 PENDING - Yellow (#FBBF24)
- 🟢 APPROVED - Green (#10B981)
- 🔴 REJECTED - Red (#EF4444)

## 🔐 Security & Permissions

### Role-Based Access Control
- **Lecturer:**
  - Can access: `/request-center`, `/request-coins`, `/competition/create`, `/competition/<id>/award`
  - Cannot access: `/bank-approvals`, `/approve-*`

- **Bank:**
  - Can access: All bank routes + approval routes
  - Can: Mint coins, approve requests, approve competitions

- **Student:**
  - Cannot access: Any of the above
  - Can only: View own NFTs, make purchases

### Protected Actions
- All routes have `@login_required`
- Role checks: `if current_user.role not in ['bank', 'lecturer']:`
- Database transactions with rollback on error
- Audit logging for all approvals

## 📊 Audit Trail

Every action creates an `AuditLog` entry:
```python
AuditLog(
    user_id=current_user.id,
    action='APPROVE_COIN_REQUEST',  # or REJECT_*, CREATE_COMPETITION, etc.
    details='Approved 500 MET for Hackathon rewards',
    timestamp=datetime.utcnow()
)
```

## 🚀 Deployment Checklist

### Step 1: Backup
```bash
# Backup production database first
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql
```

### Step 2: Run Migration
```bash
python migrate_approval_system.py
# Confirm with 'yes' when prompted
```

### Step 3: Verify Migration
- Check CoinRequest table exists
- Check Competition has new columns
- Check existing competitions updated

### Step 4: Deploy Code
```bash
git add .
git commit -m "feat: Add coin request and competition approval system"
git push vercel main
```

### Step 5: Test on Production
1. Login as lecturer → Test request coins
2. Login as bank → Test approve request
3. Login as lecturer → Test create competition with rewards
4. Login as bank → Test approve competition
5. Login as lecturer → Test award NFT with coins
6. Login as student → Verify NFT and coins received

## 📈 Database Query Examples

### Check Pending Requests
```python
from models import CoinRequest

# Get all pending
pending = CoinRequest.query.filter_by(status='PENDING').all()

# Get by lecturer
lecturer_requests = CoinRequest.query.filter_by(requester_id=LECTURER_ID).all()

# Get approved with remaining balance
available = CoinRequest.query.filter(
    CoinRequest.status == 'APPROVED',
    CoinRequest.coins_remaining > 0
).all()
```

### Check Competition Status
```python
from models import Competition

# Get pending competitions
pending = Competition.query.filter_by(approval_status='PENDING').all()

# Get competitions needing approval
need_approval = Competition.query.filter(
    Competition.status == 'PENDING'
).order_by(Competition.created_at.desc()).all()

# Get approved with coin rewards
with_rewards = Competition.query.filter(
    Competition.approval_status == 'APPROVED',
    Competition.coin_pool > 0
).all()
```

## 🐛 Common Issues & Fixes

### Issue 1: Migration fails with "column already exists"
**Fix:** Migration script checks for existing columns, safe to re-run

### Issue 2: Cannot award NFT after approval
**Check:** 
- Competition.status == 'ACTIVE'?
- Competition.approval_status == 'APPROVED'?
- current_user.role in ['lecturer', 'bank']?

### Issue 3: Coins not deducted from pool
**Check:**
- award_nft() route modified correctly?
- competition.coin_pool >= reward_amount?
- Database transaction committed?

### Issue 4: Request Center returns 404
**Check:**
- Route registered: `@app.route('/request-center')`?
- Blueprint imported: `from app import main`?
- URL correct: `/request-center` not `/request_center`?

## 📝 Testing Priorities

### Critical Path (Must Test)
1. ✅ Lecturer submits coin request → Bank approves → Coins allocated
2. ✅ Lecturer creates competition → Bank approves → Status becomes ACTIVE
3. ✅ Lecturer awards NFT+coins → Student receives both → Pool decremented
4. ✅ Blockchain transaction created for coin transfer

### Important (Should Test)
5. ✅ Rejection workflow (notes saved, no coins allocated)
6. ✅ Insufficient pool prevents award
7. ✅ Unauthorized access redirects
8. ✅ Empty states display correctly

### Nice to Have (Can Test Later)
9. ⬜ Multiple concurrent approvals
10. ⬜ Very large coin amounts (1M+)
11. ⬜ Long text in purpose/notes fields
12. ⬜ Mobile responsive layout

## 🔗 Related Files

- **Documentation:**
  - APPROVAL_SYSTEM_TESTING.md (full testing guide)
  - PROJECT_OVERVIEW_AND_LOGIN_GUIDE.md (project overview)

- **Migration:**
  - migrate_approval_system.py (run first)
  - Similar: migrate_db.py, migrate_user_profile.py

- **Models:**
  - models.py (CoinRequest, Competition, NFT, User, AuditLog)

- **Blockchain:**
  - blockchain.py (handles NFT minting, transactions)
  - network.py (blockchain network management)

## 💡 Future Enhancements

### Phase 2 (Next Sprint)
- [ ] WhatsApp notifications on approval/rejection
- [ ] Real-time updates using WebSockets
- [ ] Bulk approval for multiple requests
- [ ] Request history filtering (date range, status)
- [ ] Export reports (CSV/PDF)

### Phase 3 (Future)
- [ ] Request editing before approval
- [ ] Recurring coin allocations (monthly budget)
- [ ] Competition templates
- [ ] Student view of competitions (public leaderboard)
- [ ] Multi-level approval (requires 2+ approvers)

## 📞 Support

**Questions or Issues?**
- Check APPROVAL_SYSTEM_TESTING.md for detailed testing steps
- Review audit logs in database for action history
- Check Flask console logs for errors

**Need Help?**
- Developer: [Your Name/Team]
- Documentation: See related .md files
- Git History: `git log --oneline --grep="approval"`

---

**Implementation Date:** March 2, 2026  
**Version:** 2.0 (Approval System)  
**Status:** ✅ Ready for Testing
