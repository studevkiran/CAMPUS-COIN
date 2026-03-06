# 🦩 INNOTHON 2026 - EcoStork Token READY FOR DEMO
**Date: March 6, 2026 | Venue: Hindustan College, Mysore**

## ✅ COMPLETE CONSERVATION REBRAND DEPLOYED

### 🔐 DEMO LOGIN CREDENTIALS (All Working!)

#### **Admin - Blockchain Centre**
- **Username:** Chirag Modi
- **Password:** 8080053822
- **Role:** Bank/Admin
- **Dashboard:** Blockchain Centre Control Panel

---

#### **Forest Officers** (Previously: Lecturers)
All use password: **123456**

| Username | Category | Role |
|----------|----------|------|
| Dr. Chandrajit Mohan | Forest Officer | Lecturer |
| Arvind G | Forest Officer | Lecturer |
| Shivaprasad D L | Forest Officer | Lecturer |
| Suchithra N | Researcher | Lecturer |
| Minu B V | Researcher | Lecturer |
| Yashaswini K | Municipal Officer | Lecturer |
| Abhilasha C | Municipal Officer | Lecturer |
| Yashaswini B | Municipal Officer | Lecturer |

**Dashboard:** Forest Officer Portal
- Reward Participants (tourists/villagers)
- Request coins from Blockchain Centre
- View conservation activity history
- Create competitions/events

---

#### **Tourists/Villagers/Youth** (Previously: Students)
All use password: **123456**

| Username | Category | Role |
|----------|----------|------|
| KIRAN | Tourist | Student |
| Vidyashree C | Tourist | Student |
| Sunil V | Villager | Student |
| Kushal | Villager | Student |
| Rudani Jay Kumar | Youth Organization | Student |

**Dashboard:** Participant Dashboard
- View MET balance
- Pay at Village Stores
- View transaction history
- Receive rewards for conservation activities

---

#### **Village Stores** (Previously: Merchants)
All use password: **123456**

| Username | Category | Role |
|----------|----------|------|
| Library | Village Store | Merchant |
| Canteen | Village Store | Merchant |
| Stationary | Village Store | Merchant |
| Event | Village Store | Merchant |

**Dashboard:** Village Store Portal
- Receive payments from tourists/villagers
- View QR code for payments
- Request settlement back to Blockchain Centre
- Transaction history

---

## 🎯 DEMO WORKFLOW (5 Minutes)

### **Act 1: Tourist Arrives (30 sec)**
1. Login as **KIRAN** (password: 123456)
2. Show wallet balance
3. Explain: "Tourists earn tokens for conservation activities like:
   - Reporting stork sightings
   - Participating in cleanup drives
   - Attending conservation workshops"

### **Act 2: Forest Officer Rewards (1 min)**
1. Logout, login as **Dr. Chandrajit Mohan** (password: 123456)
2. Go to "Reward Participants" tab
3. Enter: Recipient = KIRAN, Amount = 50 MET
4. Submit reward
5. Show blockchain transaction confirmation

### **Act 3: Tourist Spends at Village Store (1 min)**
1. Logout, login as **KIRAN** (password: 123456)
2. Show updated balance (+50 MET)
3. Select "Canteen" from dropdown
4. Pay 20 MET
5. Show transaction appears in blockchain

### **Act 4: Admin Oversight (1 min)**
1. Logout, login as **Chirag Modi** (password: 8080053822)
2. Show Blockchain Centre dashboard
3. Point out:
   - Total MET in circulation
   - Recent transactions (KIRAN receiving & spending)
   - All activities recorded on blockchain
   - Settlement requests from village stores

### **Act 5: The Big Picture (1.5 min)**
**"Why Blockchain for Conservation?"**
- ✅ **Transparent**: Every token tracked from mint to spend
- ✅ **Incentivized**: Locals EARN for protecting habitat
- ✅ **Self-Sustaining**: Tokens only spendable in village → circular economy
- ✅ **Scalable**: Model works for ANY endangered species habitat
- ✅ **Proof-of-Work**: Mining difficulty ensures security

**Kokkare Bellur Impact:**
- Village hosts 300+ painted storks annually
- Tokens reward locals for: nest protection, feeding monitoring, eco-tourism guides
- 100 tokens = ₹50 (redeemable ONLY in village stores)
- Reduces human-wildlife conflict by creating economic value

---

## 🚀 SYSTEM STATUS

### **Frontend (All Conservation Themed)**
✅ Login page: Forest Officer, Tourist/Youth, Village Store buttons  
✅ Dashboard headers: "Forest Officer Portal", "Village Store Portal"  
✅ Balance displays: "Forest Officer Balance", "Village Store Balance"  
✅ Transaction terms: "tourists", "participants", "village stores"  
✅ Registration form: Conservation categories (Tourist/Villager/Youth)  
✅ Competition types: "Conservation" instead of "Academic"  
✅ Field labels: "Officer ID", "Category", "Store Name"  

### **Backend (Fully Functional)**
✅ Authentication: Working with all existing users  
✅ Role routing: bank → Blockchain Centre, lecturer → Forest Officer, etc.  
✅ Transaction processing: Payments, rewards, settlements  
✅ Blockchain: Proof-of-Work mining, immutable ledger  
✅ Database: SQLite with all user profiles intact  

### **Deployment**
✅ **Live URL:** https://campus-coin-kohl.vercel.app/  
✅ **Last Deploy:** March 6, 2026 (3 commits)
- Commit 54cec59: Dashboard portal updates
- Commit cdb935f: Registration form conservation terms
- Commit 2b6165f: Final cleanup (participant, conservation type)

✅ **Vercel Auto-Deploy:** Active (30-60 sec after push)

---

## 📱 QUICK TEST CHECKLIST

Before presenting, verify these work:

1. ✅ **Login Test**
   - Login as Chirag Modi → See Blockchain Centre dashboard
   - Login as Dr. Chandrajit Mohan → See Forest Officer portal
   - Login as KIRAN → See Tourist dashboard
   - Login as Canteen → See Village Store portal

2. ✅ **Transaction Test**
   - Forest Officer rewards KIRAN with 10 MET
   - KIRAN pays Canteen 5 MET
   - Both transactions appear in blockchain history

3. ✅ **Balance Test**
   - All users can see their MET balance on wallet card
   - Balances update after transactions

4. ✅ **Visual Test**
   - No "CampusCoin" references visible
   - All headers say "EcoStork Token 🦩"
   - Role labels show conservation terms (not education)

---

## 🏆 JUDGES' EXPECTED QUESTIONS

### **Q1: Why blockchain over a regular database?**
**A:** Immutability + transparency. Every token tracked publicly. Village/tourists can verify forest officers aren't creating fake tokens. Database = single point of failure + editable records.

### **Q2: How do villagers cash out?**
**A:** They DON'T. Tokens only spendable at registered village stores (Library, Canteen, Handicrafts). This creates circular economy keeping money IN the conservation zone.

### **Q3: Who funds the initial tokens?**
**A:** NGOs/Government seed initial MET supply to Blockchain Centre. Then it circulates: Centre → Forest Officers → Participants → Village Stores → Settlement back to Centre (recycling).

### **Q4: Proof-of-Work seems wasteful for conservation?**
**A:** Fair point! Future versions could use Proof-of-Stake. Current PoW provides educational value showing how blockchain security works. In production, we'd migrate.

### **Q5: How do you prevent fraud?**
**A:** 
- Approval workflow: New users need admin approval
- Settlement verification: Village stores can't self-mint
- Blockchain history: All transactions auditable
- Role-based access: Tourists can't reward, stores can't mine

### **Q6: Scalability?**
**A:** Current SQLite limits = ~1000 users. For state-scale: migrate to PostgreSQL + IPFS for blockchain storage. Architecture supports it (Flask + SQLAlchemy).

### **Q7: Real stork data integration?**
**A:** Next phase! API endpoints ready (see REQUEST_APPROVAL_FLOW.md). External wildlife monitoring sensors/apps can POST to `/api/reward` endpoint to auto-reward participants.

---

## 🎤 PRESENTATION SCRIPT (30 sec opener)

> "Kokkare Bellur is home to 300 endangered painted storks. The village has protected them for generations—but protection has a cost. Farmers delay crop planting, youth guide tourists for free, families tolerate noise from nesting.
>
> **What if conservation PAID?**
>
> EcoStork Token uses blockchain to reward locals. Report a new nest? 50 tokens. Guide a tour? 30 tokens. Join cleanup? 20 tokens.
>
> **But here's the key:** Tokens ONLY spend in village stores. Tourist money STAYS in conservation zone. It's a self-sustaining economic loop that values what was free—stewardship.
>
> Let me show you how a tourist named Kiran earns and spends tokens..."

---

## 🔧 TROUBLESHOOTING

### **If login fails:**
```bash
# Check Vercel deployment status
curl https://campus-coin-kohl.vercel.app/

# Verify users exist (run locally)
cd /Users/kiran/projects/educoin
python3
>>> from app import app, db, User
>>> with app.app_context():
...     users = User.query.all()
...     for u in users:
...         print(f"{u.username} | {u.role}")
```

### **If dashboard doesn't show conservation terms:**
Force browser refresh: **Cmd + Shift + R** (Mac) or **Ctrl + Shift + R** (Windows)

### **If transactions fail:**
Check Flask logs in Vercel dashboard → Deployments → Click latest → Logs

---

## 🎯 SUCCESS CRITERIA

**Minimum for passing:**
✅ Login works with conservation usernames  
✅ Dashboard shows conservation terminology  
✅ One complete transaction (reward → spend)  

**Bonus points:**
✅ Show blockchain explorer (transaction history)  
✅ Demonstrate settlement workflow (village store → admin)  
✅ Explain Proof-of-Work mining difficulty  
✅ Show mobile responsive design  

---

## 📞 EMERGENCY CONTACTS

**Team MITFGC Mysore:**
- **Kiran** (Lead Developer)
- **Vidyashree C** (Co-Developer)

**GitHub Repo:** https://github.com/studevkiran/CAMPUS-COIN  
**Live Demo:** https://campus-coin-kohl.vercel.app/  
**Documentation:** See HACKATHON_PIVOT_ECOSTORK.md for full technical details

---

## 🌟 FINAL PREP

1. ✅ Open https://campus-coin-kohl.vercel.app/ in browser
2. ✅ Bookmark these logins in separate tabs:
   - Chirag Modi (admin view)
   - Dr. Chandrajit Mohan (forest officer view)
   - KIRAN (tourist view)
   - Canteen (village store view)
3. ✅ Have INNOTHON_QUICK_REFERENCE.md open on phone for Q&A
4. ✅ Rehearse 5-minute demo once
5. ✅ Arrive 15 min early to test venue WiFi

---

**YOU'RE READY! GO WIN THIS! 🏆🦩**

*Last Updated: March 6, 2026 - All systems operational*
