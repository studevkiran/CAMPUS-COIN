# 🦩 INNOTHON 2026 - Kokkare Bellur: A Living Wetland, A Community, A Warning

## 🎓 EVENT DETAILS

**Event:** INNOTHON - 2026  
**Organized By:** Hindustan College  
**Theme:** AI-Driven Innovation for Social Impact and Sustainable Development  
**Date:** 6th March 2026  
**Time:** 8:00 AM  
**Venue:** Hindustan College  
**Event Type:** National Level Inter Collegiate Management, IT, Aviation & Cultural Fest  

---

## 👥 TEAM INFORMATION

**Team Name:** EcoStork Conservation Initiative  
**Team Members:**  
1. **Kiran** - Developer & Blockchain Architect  
2. **Vidyashree C** - Conservation Researcher & Project Lead  

**Institution:** MIT First Grade College (MITFGC), Mysore  
**Team Size:** 2 Members  
**Registration Fee:** ₹400/-  

---

## 🌊 PROJECT TOPIC

### **"Kokkare Bellur: A Living Wetland, A Community, A Warning"**

**Focus Area:** Painted Stork Conservation through Blockchain-Based Community Incentivization

**Problem Statement:**  
Kokkare Bellur, a village in Karnataka famous for its painted stork colonies, faces environmental challenges:
- Declining wetland health due to pollution
- Loss of nesting habitat from tree cutting
- Lack of incentives for local conservation efforts
- Limited tourist awareness about responsible behavior
- No transparent system to reward community participation

**Our Solution:**  
**EcoStork Token System** - A blockchain-based platform that gamifies conservation by rewarding local communities, tourists, and students for protecting painted storks and their ecosystem. Tokens are redeemable only at village stores, creating a sustainable circular economy that keeps economic benefits within the community.

---

## 🎯 Project Transformation Overview

**FROM:** Campus education reward system (CampusCoin)  
**TO:** Environmental conservation & painted stork protection blockchain (EcoStork Token)

---

## 🔄 ROLE MAPPING TRANSFORMATION

### Current Roles → New Roles

| **Old Role** | **New Role** | **Responsibilities** |
|--------------|--------------|---------------------|
| **Blockchain Centre (Admin)** | **Government Authority / Forest Department** | Mints coins, oversees entire ecosystem, verifies high-value claims |
| **Lecturer** | **Field Researcher / Wildlife Conservationist** | Verifies conservation activities, approves coin requests, monitors biodiversity |
| **Student** | **Community User** (Tourist / Local Villager / Student / Youth Organization) | Performs conservation tasks, submits proof, receives coins |
| **Merchant** | **Village Store Owner / Local Business** | Accepts EcoStork coins for goods/services (food, handicrafts, supplies) |
| **Principal (New)** | **Senior Researcher / NGO Director** | Secondary verification for large coin allocations |
| **Bank (New)** | **Conservation Fund Manager** | Manages budget allocation, releases funds after multi-sig approval |

---

## 🌿 NEW USER TYPES & CONSERVATION ACTIVITIES

### 1️⃣ **Local Community / Villagers**
**Conservation Actions:**
- Monitor wetlands (water levels, invasive species)
- Protect nesting trees from damage
- Report poaching or disturbances
- Pass traditional knowledge to youth

**Coin Request Example:**
```
Activity: Weekly wetland monitoring
Evidence: Photos of nesting area + log sheet
Coins Requested: 50 EcoStork Tokens
```

---

### 2️⃣ **Tourists (Responsible Tourism)**
**Conservation Actions:**
- Pick up plastic/trash from bird habitats
- Follow nesting zone guidelines
- Avoid flash photography near nests
- Share conservation awareness on social media

**Coin Request Example:**
```
Activity: Collected 5kg plastic waste from lake shore
Evidence: Photo of trash bags + GPS location
Coins Requested: 30 EcoStork Tokens
```

---

### 3️⃣ **Students & Youth Organizations**
**Conservation Actions:**
- Organize lake cleaning drives
- Run awareness campaigns in schools
- Create educational content (videos, posters)
- Conduct bird population surveys

**Coin Request Example:**
```
Activity: Awareness program in 3 schools (200 students reached)
Evidence: Event photos + attendance sheets + social media posts
Coins Requested: 100 EcoStork Tokens
```

---

### 4️⃣ **Bird Treatment & Rescue**
**Conservation Actions:**
- Treat injured painted storks
- Remove fishing nets from wings
- Report sick birds to forest dept
- Provide temporary shelter for fallen chicks

**Coin Request Example:**
```
Activity: Rescued and treated injured stork with tangled fishing line
Evidence: Before/After photos + veterinary receipt
Coins Requested: 150 EcoStork Tokens
```

---

## 🔗 CROSS-WEBSITE INTEGRATION ARCHITECTURE

### **System Flow - Request Only:**

```
[YOUR CONSERVATION WEBSITE]          [CAMPUSCOIN PLATFORM]
  (Task Submission ONLY)              (Complete Blockchain System)
                                      https://campus-coin-kohl.vercel.app/
         │                                     │
         │                                     │
    User submits task                    ✅ User Login/Register
    + Photo proof                        ✅ Wallet Management
         │                                     │
         │──── API Request ───────────────────>│
         │     (JSON data)                     │
         │                               Admin reviews request
         │                               Views photos + description
         │                                     │
         │                               Clicks "Approve" button
         │                                     │
         │                               🪙 COINS AUTOMATICALLY  
         │                                  TRANSFERRED TO WALLET
         │                                     │
         │<──── Webhook (optional) ───────────│
         │     "Request approved"              │
         │                                     │
    Show success message                User spends at village stores
```

**IMPORTANT:** 
- ❌ Your website does NOT handle login/approval/coin transfers
- ✅ Your website ONLY sends requests to CampusCoin
- ✅ CampusCoin handles ALL blockchain operations

---

## 🛠️ HOW TO MAKE API REQUESTS FROM EXTERNAL WEBSITE

### **Step 1: Create API Endpoint in app.py**

Add this route to accept external coin requests:

```python
@app.route('/api/request_coins', methods=['POST'])
def api_request_coins():
    """
    External API endpoint for submitting coin requests
    """
    data = request.json
    
    # Validate API key
    api_key = request.headers.get('X-API-Key')
    if api_key != os.getenv('EXTERNAL_API_KEY'):
        return jsonify({"error": "Unauthorized"}), 401
    
    # Required fields
    required = ['user_phone', 'activity_type', 'evidence_url', 'coins_requested', 'description']
    if not all(field in data for field in required):
        return jsonify({"error": "Missing required fields"}), 400
    
    # Create coin request in database
    new_request = CoinRequest(
        requester_phone=data['user_phone'],
        activity_type=data['activity_type'],  # 'bird_rescue', 'trash_cleanup', 'awareness', 'monitoring'
        evidence_url=data['evidence_url'],  # Photo URL from your external site
        coins_requested=data['coins_requested'],
        description=data['description'],
        gps_location=data.get('gps_location', ''),
        status='pending',  # Will be reviewed by Researcher/Admin
        submitted_at=datetime.now()
    )
    
    db.session.add(new_request)
    db.session.commit()
    
    # Send WhatsApp notification to admin
    notify_admin_new_request(new_request.id)
    
    return jsonify({
        "success": True,
        "request_id": new_request.id,
        "message": "Coin request submitted successfully. Admin will review within 24 hours."
    }), 201
```

---

### **Step 2: Make Request from Your External Website (JavaScript)**

```javascript
// On your external task submission website
async function submitCoinRequest(activityData) {
    const response = await fetch('https://campus-coin-kohl.vercel.app/api/request_coins', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-API-Key': 'your-secret-api-key-here'  // Store in environment variable
        },
        body: JSON.stringify({
            user_phone: activityData.userPhone,  // User's WhatsApp number
            activity_type: activityData.type,  // 'bird_rescue', 'trash_cleanup', 'awareness', 'monitoring'
            evidence_url: activityData.photoUrl,  // Uploaded photo on your site
            coins_requested: activityData.coinsRequested,
            description: activityData.description,
            gps_location: activityData.gps  // Optional
        })
    });
    
    const result = await response.json();
    
    if (result.success) {
        alert(`✅ Request submitted! ID: ${result.request_id}`);
        // Show user the request is pending approval
    } else {
        alert(`❌ Error: ${result.error}`);
    }
}

// Example usage
document.getElementById('submit-task-btn').addEventListener('click', () => {
    submitCoinRequest({
        userPhone: '+919876543210',
        type: 'trash_cleanup',
        photoUrl: 'https://your-site.com/uploads/trash-photo.jpg',
        coinsRequested: 30,
        description: 'Collected 5kg plastic from lake shore near nesting area',
        gps: '12.3456, 77.1234'
    });
});
```

---

### **Step 3: Webhook Callback (Optional)**

After admin approves, send callback to your external site:

```python
# In app.py after admin approves request
@app.route('/approve_coin_request/<int:request_id>', methods=['POST'])
@login_required
def approve_coin_request(request_id):
    coin_request = CoinRequest.query.get_or_404(request_id)
    
    # Approve and transfer coins
    coin_request.status = 'approved'
    user = User.query.filter_by(phone=coin_request.requester_phone).first()
    user.balance += coin_request.coins_requested
    
    db.session.commit()
    
    # Send callback to external website
    requests.post('https://your-external-site.com/api/coin-approved', json={
        'request_id': coin_request.id,
        'user_phone': coin_request.requester_phone,
        'coins_awarded': coin_request.coins_requested,
        'approved_at': datetime.now().isoformat()
    })
    
    return jsonify({"success": True})
```

---

## 📝 DATABASE SCHEMA CHANGES NEEDED

### **New Tables:**

```python
class CoinRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    requester_phone = db.Column(db.String(20))
    activity_type = db.Column(db.String(50))  # 'bird_rescue', 'trash_cleanup', 'awareness', 'monitoring'
    evidence_url = db.Column(db.String(500))  # Photo/video proof
    coins_requested = db.Column(db.Integer)
    description = db.Column(db.Text)
    gps_location = db.Column(db.String(100))
    status = db.Column(db.String(20))  # 'pending', 'approved', 'rejected'
    reviewer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    reviewed_at = db.Column(db.DateTime)
    submitted_at = db.Column(db.DateTime, default=datetime.now)
```

---

## 🎨 UI CHANGES NEEDED

### **1. Admin Dashboard → Government/Researcher Dashboard**
- Change title: "Blockchain Centre Admin" → "Conservation Authority Dashboard"
- Replace "Award Coins to Students" → "Review Conservation Requests"
- Add "Pending Activities" table with photo preview
- Add approve/reject buttons with comments

### **2. Student Dashboard → Community User Dashboard**
- Change "Academic Achievements" → "Conservation Impact"
- Show "Activities Completed", "Coins Earned", "CO₂ Offset"
- Add "Submit New Activity" button (redirects to external site)

### **3. Merchant Dashboard → Village Store Dashboard**
- Same functionality, just rebrand
- "Accept payment from students" → "Accept payment from eco-warriors"

---

## 🚀 IMPLEMENTATION CHECKLIST

### Phase 1: Core Changes
- [ ] Update `models.py` - change role names in User model
- [ ] Create `CoinRequest` model for activity submissions
- [ ] Add `/api/request_coins` endpoint in `app.py`
- [ ] Update all template headers/titles with conservation theme

### Phase 2: UI Rebrand
- [ ] `templates/admin.html` → `templates/conservation_admin.html`
- [ ] Change "CampusCoin" logo to "EcoStork Token" 
- [ ] Replace graduation cap icons with bird/leaf icons
- [ ] Update color scheme (green/blue nature theme)

### Phase 3: Integration
- [ ] Set up API key authentication
- [ ] Test API endpoint with Postman
- [ ] Create webhook for approval notifications
- [ ] Add photo upload capability

### Phase 4: Testing
- [ ] Test full flow: Submit → Review → Approve → Coins credited
- [ ] Test from external website API call
- [ ] Verify merchant can accept EcoStork coins

---

## 🔐 SECURITY CONSIDERATIONS

1. **API Key:** Store in Vercel environment variables
   ```bash
   EXTERNAL_API_KEY=your-random-32-char-key
   ```

2. **Photo Verification:** 
   - Require GPS metadata in photos
   - Implement image hashing to prevent resubmission
   - Add human review step for high-value claims

3. **Rate Limiting:**
   - Max 10 requests per user per day
   - Prevent spam/abuse

---

## 📌 EXAMPLE ACTIVITY TYPES & COIN VALUES

| Activity | Coins | Verification Level |
|----------|-------|-------------------|
| Daily wetland monitoring | 20 | Auto (photo + GPS) |
| Clean 1kg trash | 10 | Auto |
| Bird rescue & treatment | 150 | Manual (Researcher) |
| School awareness program | 100 | Manual (Government) |
| Report poaching | 200 | Manual (Government) |
| Plant 10 native trees | 50 | Auto (photo + GPS) |
| Social media conservation post | 5 | Auto |

---

## 🎯 HACKATHON PRESENTATION POINTS

**Problem Statement:**
"Painted storks are endangered due to habitat loss, pollution, and lack of community engagement. Current conservation efforts lack transparency and fail to incentivize local participation."

**Solution:**
"EcoStork Token - A blockchain-based reward system that gamifies conservation. Local communities earn immutable, verifiable tokens for protecting painted storks and their ecosystem. Tokens can be spent at village stores, creating a circular economy that benefits both wildlife and people."

**Tech Highlights:**
- Blockchain for transparent, tamper-proof conservation records
- Cross-website API integration for decentralized task submission
- Multi-signature approval (Researcher + Government) prevents fraud
- WhatsApp notifications for rural accessibility

**Impact:**
- Incentivizes conservation behavior
- Creates alternative income for local communities
- Provides verifiable data for researchers
- Builds sustainable eco-tourism economy

---

## 🔄 QUICK START COMMANDS

```bash
# 1. Update database schema
python migrate_db.py

# 2. Change user roles in database
UPDATE user SET role = 'researcher' WHERE role = 'lecturer';
UPDATE user SET role = 'community' WHERE role = 'student';
UPDATE user SET role = 'government' WHERE role = 'admin';

# 3. Test API endpoint
curl -X POST https://campus-coin-kohl.vercel.app/api/request_coins \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "user_phone": "+919876543210",
    "activity_type": "trash_cleanup",
    "evidence_url": "https://example.com/photo.jpg",
    "coins_requested": 30,
    "description": "Cleaned lake shore"
  }'
```

---

## 📞 NEED HELP?

If you need help implementing:
1. API endpoint creation
2. Database migration scripts
3. UI template changes
4. External website integration code

Just ask! I can write the actual code for any of these components.
