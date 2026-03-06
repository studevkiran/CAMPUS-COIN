# 🔄 Request → Approval → Coin Transfer Flow

## 📌 SIMPLE ARCHITECTURE

```
┌─────────────────────────────────┐
│   YOUR CONSERVATION WEBSITE     │
│  (Task Submission Portal)       │
│                                 │
│  • User selects role            │
│  • User completes conservation  │
│  • User uploads photo proof     │
│  • Sends request to CampusCoin  │ ──────┐
└─────────────────────────────────┘       │
                                          │ API Request
                                          │ (JSON Data)
                                          ▼
┌─────────────────────────────────────────────────────┐
│   CAMPUSCOIN BLOCKCHAIN PLATFORM                    │
│   https://campus-coin-kohl.vercel.app/              │
│                                                     │
│   ✅ User Login/Register                           │
│   ✅ Admin Dashboard                               │
│   ✅ Request Review & Approval                     │
│   ✅ Coin Transfer to Wallet                       │
│   ✅ Village Store Redemption                      │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 WHAT EACH SYSTEM DOES

### 🌐 YOUR CONSERVATION WEBSITE (External)
**Purpose:** Task submission ONLY

**Features:**
- Role selection UI (Community, Tourist, Student)
- Conservation action forms
- Photo upload interface
- Description text fields
- GPS location capture
- **Submit button → Sends API request to CampusCoin**

**Does NOT handle:**
- ❌ User authentication/login
- ❌ Coin wallet management
- ❌ Request approval
- ❌ Coin transfers
- ❌ Blockchain transactions

---

### 🏦 CAMPUSCOIN PLATFORM (Vercel)
**Purpose:** Complete blockchain & approval system

**Features:**
1. **User Management**
   - Login/Registration (Phone + Password)
   - Wallet creation for each user
   - Balance tracking
   - Transaction history

2. **Admin Dashboard**
   - View all pending requests
   - See photo proof + description
   - Approve or Reject actions
   - **One-click coin transfer on approval**

3. **Government/Researcher Dashboard**
   - Review conservation activities
   - Verify authenticity
   - Multi-signature approval (optional)

4. **Merchant Dashboard**
   - Accept coins from users
   - Scan QR codes
   - Redeem for village products

5. **Blockchain Backend**
   - Immutable transaction ledger
   - Proof-of-Work mining
   - Wallet balance management

---

## 📝 COMPLETE USER JOURNEY

### Step 1: User Registration
**Location:** CampusCoin Platform
```
User visits: https://campus-coin-kohl.vercel.app/register
Fills: Name, Phone, Role (community/tourist/student)
Creates: Account + Blockchain Wallet
Initial Balance: 0 tokens
```

### Step 2: Complete Conservation Task
**Location:** Real World
```
Example (Tourist):
- Collects 5kg plastic from lake shore
- Takes before/after photos
- Notes GPS location
```

### Step 3: Submit Request
**Location:** Your Conservation Website
```
User visits your website
Selects: "Trash Collection" action
Uploads: 2 photos (before + after)
Writes: "Collected 5kg plastic near nesting area"
Clicks: "Submit to CampusCoin"

↓ Your website sends API request:

POST https://campus-coin-kohl.vercel.app/api/request_coins
{
  "user_phone": "+919876543210",
  "activity_type": "trash_cleanup",
  "evidence_urls": ["photo1.jpg", "photo2.jpg"],
  "coins_requested": 100,
  "description": "Collected 5kg plastic...",
  "gps_location": "12.3456, 77.1234"
}
```

### Step 4: Admin Reviews Request
**Location:** CampusCoin Platform Admin Dashboard
```
Admin logs in: https://campus-coin-kohl.vercel.app/login
Role: Government/Researcher

Sees pending request:
┌─────────────────────────────────────────┐
│ Request #1234                           │
│ User: +919876543210                     │
│ Activity: Trash Cleanup                 │
│ Coins Requested: 100 tokens             │
│ Photos: [View Gallery]                  │
│ Description: "Collected 5kg plastic..." │
│ GPS: 12.3456, 77.1234                   │
│                                         │
│ [Approve ✅]  [Reject ❌]               │
└─────────────────────────────────────────┘
```

### Step 5: Coin Transfer (Automatic)
**Location:** CampusCoin Backend
```
When admin clicks "Approve":

1. Update request status: pending → approved
2. Find user wallet by phone number
3. Add coins to wallet balance
4. Create blockchain transaction:
   FROM: Conservation_Reserve_Wallet
   TO: User_Wallet (+919876543210)
   AMOUNT: 100 tokens
   REASON: "Trash cleanup verified"

5. Mine new block with transaction
6. Update user balance: 0 → 100 tokens
7. Send WhatsApp notification to user

✅ Done! User can now spend coins.
```

### Step 6: Redeem at Village Store
**Location:** CampusCoin Platform (User Dashboard)
```
User logs in: https://campus-coin-kohl.vercel.app/login
Sees balance: 100 tokens

Visits village store:
- Shows QR code or phone number
- Merchant scans/enters phone
- Selects amount: 50 tokens (= ₹25)
- User confirms payment
- Balance updated: 100 → 50 tokens

Merchant receives ₹25 credit from conservation fund.
```

---

## 🔧 API ENDPOINT FOR YOUR WEBSITE

### POST /api/request_coins

**Purpose:** Submit conservation action request from external website

**Headers:**
```javascript
{
  "Content-Type": "application/json",
  "X-API-Key": "your-secret-api-key"  // Set in Vercel env vars
}
```

**Request Body:**
```json
{
  "user_phone": "+919876543210",
  "activity_type": "trash_cleanup",  // or bird_rescue, awareness_campaign, etc.
  "evidence_urls": ["https://yoursite.com/uploads/photo1.jpg", "photo2.jpg"],
  "coins_requested": 100,
  "description": "Collected 5kg plastic from lake area",
  "gps_location": "12.3456, 77.1234"  // Optional
}
```

**Response (Success):**
```json
{
  "success": true,
  "request_id": 1234,
  "message": "Request submitted successfully. Admin will review within 24 hours.",
  "estimated_approval_time": "2026-03-07T10:00:00Z"
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "User not found. Please register at CampusCoin first."
}
```

---

## 💻 JAVASCRIPT CODE FOR YOUR WEBSITE

### Submit Request Function

```javascript
// Add this to your conservation website
async function submitConservationRequest(activityData) {
    try {
        const response = await fetch('https://campus-coin-kohl.vercel.app/api/request_coins', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': 'YOUR_API_KEY_HERE'  // Get from Kiran
            },
            body: JSON.stringify({
                user_phone: activityData.userPhone,
                activity_type: activityData.type,
                evidence_urls: activityData.photoUrls,  // Array of uploaded photo URLs
                coins_requested: activityData.coins,
                description: activityData.description,
                gps_location: activityData.gps || ''
            })
        });

        const result = await response.json();

        if (result.success) {
            // Show success message
            showSuccessModal(`
                ✅ Request Submitted!
                Request ID: ${result.request_id}
                
                Your conservation action has been sent to CampusCoin for approval.
                You'll receive a WhatsApp notification when approved.
                
                Track your request at: https://campus-coin-kohl.vercel.app/
            `);
        } else {
            // Show error
            showErrorModal(`❌ ${result.error}`);
        }
    } catch (error) {
        showErrorModal('Network error. Please try again.');
    }
}

// Example usage
document.getElementById('submit-action-btn').addEventListener('click', () => {
    const formData = {
        userPhone: document.getElementById('phone').value,
        type: document.getElementById('activity-type').value,
        photoUrls: uploadedPhotoUrls,  // From your photo upload component
        coins: calculateCoins(activityType),  // Your coin calculation logic
        description: document.getElementById('description').value,
        gps: getCurrentGPSLocation()  // Optional
    };

    submitConservationRequest(formData);
});
```

---

## 🔐 SECURITY & VALIDATION

### On Your Website:
- ✅ Validate phone number format (+91xxxxxxxxxx)
- ✅ Ensure at least 1 photo uploaded
- ✅ Minimum description length (20 characters)
- ✅ Store API key in environment variable (NOT in frontend code)

### On CampusCoin:
- ✅ API key authentication
- ✅ Check user exists before accepting request
- ✅ Rate limiting (max 10 requests per user per day)
- ✅ Human review for all requests (no auto-approval)
- ✅ Photo URL validation
- ✅ Duplicate request prevention

---

## 📊 ACTIVITY TYPES & TOKEN VALUES

| Activity Type | Code | Tokens | Review Time |
|---------------|------|--------|-------------|
| Bird Rescue | `bird_rescue` | 200 | 24-48 hours |
| Trash Cleanup | `trash_cleanup` | 100 | 12 hours |
| Awareness Campaign | `awareness_campaign` | 150 | 24 hours |
| Wetland Monitoring | `wetland_monitoring` | 100 | 12 hours |
| Tree Protection | `tree_protection` | 150 | 24 hours |
| Traditional Knowledge | `traditional_knowledge` | 150 | 48 hours |
| Plastic Pledge | `plastic_pledge` | 50 | 6 hours |
| School Workshop | `school_workshop` | 180 | 24-48 hours |
| Research Study | `research_study` | 200 | 48-72 hours |

---

## 🎯 HACKATHON DEMO FLOW

### Demo Script (3 minutes):

**1. Show Problem (30 sec):**
"Painted storks are endangered. Current conservation efforts lack transparency and fail to incentivize local participation."

**2. Show Your Website (45 sec):**
- Open conservation action portal
- Select "Tourist" role
- Choose "Trash Cleanup" action
- Upload before/after photos
- Click "Submit to CampusCoin"
- Show success message with request ID

**3. Show CampusCoin Admin (60 sec):**
- Open https://campus-coin-kohl.vercel.app/login
- Login as Government admin
- Navigate to "Pending Requests" dashboard
- Show the request just submitted
- View photos in gallery
- Click "Approve" button
- Show coin transfer confirmation

**4. Show User Wallet (45 sec):**
- Login as the user (tourist)
- Show updated wallet balance: 100 tokens
- Navigate to "Village Stores" section
- Show redemption options (groceries, handicrafts)
- Explain: "100 tokens = ₹50 value, usable only in village"
- Show blockchain explorer with transaction

**5. Impact Summary (30 sec):**
"✅ Transparent conservation tracking
✅ Economic benefit to local community
✅ Immutable proof of actions
✅ Sustainable circular economy
✅ Youth engagement through gamification"

---

## 🚀 DEPLOYMENT CHECKLIST

### Your Conservation Website:
- [ ] Photo upload functionality working
- [ ] API endpoint configured with correct URL
- [ ] API key stored in environment variable
- [ ] Form validation implemented
- [ ] Success/error modals designed
- [ ] Link to CampusCoin registration for new users

### CampusCoin Platform:
- [ ] `/api/request_coins` endpoint deployed
- [ ] API key set in Vercel environment variables
- [ ] Admin dashboard shows pending requests
- [ ] Photo gallery viewer working
- [ ] Approve/Reject buttons functional
- [ ] Coin transfer logic tested
- [ ] WhatsApp notifications configured

---

## 📞 INTEGRATION SUPPORT

Need to implement the API endpoint on CampusCoin? Here's what's needed:

1. **Create CoinRequest Model** (if not exists)
2. **Add API Route** to `app.py` or `api/index.py`
3. **Update Admin Dashboard** to show requests
4. **Add Approval Logic** to transfer coins
5. **Test End-to-End** with your external website

Contact Details:
- **CampusCoin GitHub:** https://github.com/studevkiran/CAMPUS-COIN
- **Live Platform:** https://campus-coin-kohl.vercel.app/

---

## ✨ KEY TAKEAWAY

```
┌──────────────────────────────────────────────────┐
│                                                  │
│  YOUR WEBSITE = Request Submission Interface    │
│                                                  │
│  CAMPUSCOIN  = Complete Blockchain Backend      │
│                + User Login                      │
│                + Admin Approval                  │
│                + Coin Transfers                  │
│                + Village Store Redemption        │
│                                                  │
│  SEPARATION OF CONCERNS = Clean Architecture    │
│                                                  │
└──────────────────────────────────────────────────┘
```

Your conservation website focuses on **user experience** for submitting tasks.
CampusCoin handles all the **complex blockchain logic** and **approval workflow**.

**Simple. Clean. Scalable.** 🚀
