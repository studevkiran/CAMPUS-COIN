# Request & Approval System Testing Guide

## Overview
Complete testing guide for the lecturer coin request and competition approval workflow implemented in the CampusCoin platform.

## System Components

### 1. Database Models
- **CoinRequest** (`models.py` lines 159-180)
  - Tracks lecturer coin requests
  - Fields: requester_id, amount, purpose, request_type, status, approval fields
  - Relationships: requester (User), approver (User)

- **Competition** (Enhanced with approval fields)
  - Added: approval_status, approved_by, approved_at, approval_notes
  - Added: coin_pool, coin_reward_first/second/third/participation
  - Default status changed from 'ACTIVE' to 'PENDING'

### 2. Routes (app.py)
- `GET /request-center` - Lecturer dashboard for requests
- `POST /request-coins` - Submit coin request
- `GET /bank-approvals` - Bank approval dashboard
- `POST /approve-coin-request/<id>` - Approve/reject coin request
- `POST /approve-competition/<id>` - Approve/reject competition
- `POST /competition/create` - Create competition (now with PENDING status)
- `POST /competition/<id>/award` - Award NFT+coins (deducts from coin pool)

### 3. Templates
- `request_center.html` - Lecturer view of requests and competitions
- `request_coins.html` - Coin request submission form
- `bank_approvals.html` - Bank approval interface
- `create_competition.html` - Enhanced with coin reward fields
- `lecturer_dashboard.html` - Updated with Request Center link
- `bank_dashboard.html` - Added Approvals tab

## Testing Workflow

### Phase 1: Database Migration
```bash
python migrate_approval_system.py
```

**Expected Results:**
- CoinRequest table created
- Competition table updated with 9 new columns
- Existing competitions updated to PENDING status
- Migration logged in audit_log

**Verification:**
```python
# In Python/Flask shell
from app import app, db
from models import CoinRequest, Competition

with app.app_context():
    # Check CoinRequest table
    requests = CoinRequest.query.all()
    print(f"CoinRequest table: {len(requests)} records")
    
    # Check Competition columns
    comp = Competition.query.first()
    print(f"Has approval_status: {hasattr(comp, 'approval_status')}")
    print(f"Has coin_pool: {hasattr(comp, 'coin_pool')}")
```

### Phase 2: Lecturer Coin Request Flow

#### Test Case 1: Submit Coin Request
1. **Login as Lecturer**
   - Navigate to Lecturer Dashboard
   - Click "Request Center" card (new yellow gradient card)

2. **Submit Request**
   - Click "Request Coins" button
   - Fill form:
     - Amount: 500 MET
     - Type: REWARD
     - Purpose: "Hackathon 2026 prizes for top 3 winners"
   - Submit

3. **Expected Results:**
   - Redirected to Request Center
   - New request visible with PENDING status
   - Yellow badge shows "PENDING"
   - Request displays: amount, type, purpose, requested date

#### Test Case 2: View Request Status
1. **From Request Center**
   - See "My Coin Requests" section
   - Should show:
     - Request amount and status badge
     - Request type and purpose
     - Requested timestamp
     - Empty state if no requests

2. **Expected UI:**
   - PENDING: Yellow badge
   - APPROVED: Green badge with checkmark
   - REJECTED: Red badge with X

### Phase 3: Bank Approval Flow

#### Test Case 3: Bank Views Pending Requests
1. **Login as Bank**
   - Navigate to Bank Dashboard
   - Click "Approvals" tab (new tab between Mint and Rewards)

2. **Alternative: Direct Link**
   - Navigate to `/bank-approvals`

3. **Expected Display:**
   - Stats cards showing:
     - Pending Coin Requests count
     - Pending Competitions count
     - Approved/Rejected today counts
   - Pending Coin Requests section with:
     - Amount in MET
     - Request type badge
     - Requester info (username, role)
     - Requested timestamp
     - Purpose in expandable box
     - Notes textarea
     - Approve/Reject buttons

#### Test Case 4: Approve Coin Request
1. **From Bank Approvals**
   - Locate pending request
   - Optional: Add notes "Approved for academic excellence program"
   - Click "✓ Approve"

2. **Expected Results:**
   - Success flash message
   - Request status → APPROVED
   - approved_by → current_user.id
   - approved_at → current timestamp
   - Coins added to lecturer's available balance
   - AuditLog entry created
   - Request moves to Recent Decisions

3. **Database Verification:**
   ```python
   req = CoinRequest.query.filter_by(id=REQUEST_ID).first()
   assert req.status == 'APPROVED'
   assert req.approved_by is not None
   assert req.approved_at is not None
   assert req.coins_remaining == req.amount
   ```

#### Test Case 5: Reject Coin Request
1. **From Bank Approvals**
   - Locate pending request
   - Add rejection notes: "Insufficient justification. Please provide more details."
   - Click "✕ Reject"

2. **Expected Results:**
   - Warning flash message
   - Request status → REJECTED
   - No coins allocated
   - AuditLog entry with rejection
   - Visible in Recent Decisions with notes

### Phase 4: Competition Creation with Coin Rewards

#### Test Case 6: Create Competition with Rewards
1. **Login as Lecturer**
   - Navigate to Request Center or Competitions tab
   - Click "Create Competition"

2. **Fill Competition Form:**
   - Name: "Winter Hackathon 2026"
   - Description: "24-hour coding challenge"
   - Type: Technical
   - Start Date: 2026-03-15
   - End Date: 2026-03-16
   - Max Winners: 3
   
   **Coin Rewards Section (NEW):**
   - Total Coin Pool: 300 MET
   - 1st Place: 150 MET
   - 2nd Place: 100 MET
   - 3rd Place: 50 MET
   - Participation: 0 MET

3. **Submit Competition**

4. **Expected Results:**
   - Redirected to Request Center
   - Competition shows PENDING status
   - Orange "PENDING APPROVAL" badge
   - Competition not visible to students yet
   - Lecturer sees: "Awaiting bank approval"

#### Test Case 7: Bank Approves Competition
1. **Login as Bank**
   - Go to Bank Approvals (`/bank-approvals`)
   - Scroll to "Pending Competitions" section

2. **Expected Display:**
   - Competition name and type badge
   - Creator info
   - Date range
   - Description
   - Coin Rewards breakdown (if coin_pool > 0)

3. **Approve Competition:**
   - Optional: Add notes "Great initiative, approved!"
   - Click "✓ Approve"

4. **Expected Results:**
   - Status → ACTIVE
   - approval_status → APPROVED
   - approved_by → bank user ID
   - approved_at → timestamp
   - Competition now visible to all users
   - Lecturer can now award NFTs

### Phase 5: Award NFTs with Coin Distribution

#### Test Case 8: Award NFT Certificate + Coins
1. **Login as Lecturer**
   - Navigate to approved competition
   - Click "Award Winners"

2. **Award to Student:**
   - Select student from dropdown
   - Choose achievement: "First Place"
   - Submit

3. **Expected Results:**
   - NFT certificate minted on blockchain
   - Student receives coin reward:
     - First Place: coin_reward_first (150 MET)
     - Second Place: coin_reward_second (100 MET)
     - Third Place: coin_reward_third (50 MET)
     - Participation: coin_reward_participation
   - Competition.coin_pool deducted by reward amount
   - Blockchain transaction created
   - Student balance updated
   - Success flash message

4. **Database Verification:**
   ```python
   nft = NFT.query.filter_by(competition_id=COMP_ID).first()
   assert nft.owner_id == STUDENT_ID
   
   comp = Competition.query.get(COMP_ID)
   assert comp.coin_pool == 300 - 150  # Pool reduced
   
   student = User.query.get(STUDENT_ID)
   assert student.wallet_balance >= 150  # Received coins
   ```

#### Test Case 9: Multiple Winners
1. **Award to multiple students:**
   - 1st Place: Student A → 150 MET
   - 2nd Place: Student B → 100 MET
   - 3rd Place: Student C → 50 MET

2. **Expected coin_pool:**
   - Initial: 300 MET
   - After awards: 0 MET (300 - 150 - 100 - 50)

3. **Validation:**
   - Cannot award if coin_pool insufficient
   - Each student receives correct amount
   - All transactions on blockchain

### Phase 6: Edge Cases & Error Handling

#### Test Case 10: Insufficient Coin Pool
1. **Setup:** Competition with coin_pool = 100 MET
2. **Try to award:** 1st place (150 MET reward)
3. **Expected:** Error flash message, award prevented

#### Test Case 11: Unauthorized Access
1. **Student tries to access:**
   - `/request-center` → Redirect (lecturers only)
   - `/bank-approvals` → Redirect (bank only)
   - `/approve-coin-request/<id>` → Redirect (bank only)

#### Test Case 12: Duplicate Request Approval
1. **Try to approve already approved request**
2. **Expected:** Handled gracefully, no double allocation

#### Test Case 13: Competition Without Coin Rewards
1. **Create competition with coin_pool = 0**
2. **Award NFT only (no coins)**
3. **Expected:** Student receives NFT but no coin transaction

### Phase 7: UI/UX Testing

#### Test Case 14: Request Center Dashboard
**Visual Elements:**
- Quick Actions cards prominent
- Status badges color-coded:
  - PENDING: Yellow (#FBBF24)
  - APPROVED: Green (#10B981)
  - REJECTED: Red (#EF4444)
- Request cards show all info clearly
- Competitions list with award button (only for approved)

#### Test Case 15: Bank Approvals Dashboard
**Visual Elements:**
- Stats cards at top with counts
- Pending requests clearly separated
- Approve/Reject buttons distinct colors
- Notes textarea visible
- Empty states when no pending items

#### Test Case 16: Lecturer Dashboard Integration
**Check:**
- "Request Center" card visible in Competitions tab
- Card has yellow gradient background
- Icon and description clear
- Links to correct route

#### Test Case 17: Bank Dashboard Integration
**Check:**
- "Approvals" tab between Mint and Rewards
- Tab badge if pending items
- Tab content explains workflow
- Link to full approval dashboard

## Test Data Setup

### SQL Commands for Test Data

```sql
-- Create test lecturer
INSERT INTO user (username, email, password_hash, role, status)
VALUES ('test_lecturer', 'lecturer@test.com', 'hash', 'lecturer', 'approved');

-- Create test students
INSERT INTO user (username, email, password_hash, role, status)
VALUES 
('student_a', 'a@test.com', 'hash', 'student', 'approved'),
('student_b', 'b@test.com', 'hash', 'student', 'approved'),
('student_c', 'c@test.com', 'hash', 'student', 'approved');

-- Optional: Create test coin request
INSERT INTO coin_request (requester_id, amount, purpose, request_type, status)
VALUES (LECTURER_ID, 500, 'Test hackathon rewards', 'REWARD', 'PENDING');
```

## Success Criteria

### Functional Requirements
- ✅ Lecturers can request coins from Request Center
- ✅ Bank can approve/reject coin requests
- ✅ Approved coins tracked per request
- ✅ Competitions created with PENDING status
- ✅ Bank can approve/reject competitions
- ✅ NFT awards distribute coins automatically
- ✅ Coin pool decremented correctly
- ✅ All actions logged in audit_log
- ✅ Blockchain transactions for coin transfers

### Non-Functional Requirements
- ✅ UI responsive on mobile/desktop
- ✅ Status badges clearly visible
- ✅ Forms validated (required fields)
- ✅ Flash messages for user feedback
- ✅ Empty states for no data
- ✅ Loading states if applicable
- ✅ Error handling for edge cases

## Known Issues & Limitations

1. **Current Limitation:** Cannot edit competition after submission
   - **Future:** Add edit functionality for PENDING competitions

2. **Current Limitation:** No bulk approval
   - **Future:** Add checkbox selection for batch approval

3. **Current Limitation:** No notification system
   - **Future:** WhatsApp/email notifications on approval/rejection

4. **Current Limitation:** No coin request history filtering
   - **Future:** Add date range and status filters

## Rollback Plan

If issues arise:

1. **Revert Database:**
   ```sql
   DROP TABLE coin_request;
   ALTER TABLE competition DROP COLUMN approval_status;
   -- (continue for all added columns)
   ```

2. **Revert Code:**
   ```bash
   git revert <commit-hash>
   git push
   ```

3. **Clear User Sessions:**
   - Delete instance/ folder
   - Restart app

## Performance Considerations

- **Database Queries:** Optimized with relationships (lazy loading)
- **Page Load:** Paginate if coin_requests > 50
- **Blockchain:** Award transaction may take 1-2 seconds

## Security Checklist

- ✅ @login_required on all routes
- ✅ Role-based access control
- ✅ CSRF protection (Flask-WTF)
- ✅ SQL injection prevented (SQLAlchemy ORM)
- ✅ Input validation on forms
- ✅ Audit logging for critical actions

## Deployment Steps

1. **Backup Production Database**
2. **Run Migration Script**
   ```bash
   python migrate_approval_system.py
   ```
3. **Deploy Code**
   ```bash
   git push vercel main
   ```
4. **Verify Environment Variables** (none new required)
5. **Test on Staging** (if available)
6. **Monitor Logs** for errors
7. **Announce to Users** (new feature available)

## Contact & Support

- **Developer:** [Your Name]
- **Date Implemented:** March 2, 2026
- **Version:** 2.0 (Approval System)
- **Documentation:** See PROJECT_OVERVIEW_AND_LOGIN_GUIDE.md
