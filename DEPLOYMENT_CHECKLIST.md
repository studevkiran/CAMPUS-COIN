# Pre-Deployment Checklist: Coin Request & Approval System

## ✅ Code Implementation Status

### Backend (Python/Flask)
- [x] CoinRequest model created (models.py lines 159-180)
- [x] Competition model enhanced with approval fields (models.py lines 115-140)
- [x] request_center() route implemented (GET)
- [x] request_coins() route implemented (GET/POST)
- [x] bank_approvals() route implemented (GET)
- [x] approve_coin_request() route implemented (POST)
- [x] approve_competition() route implemented (POST)
- [x] create_competition() modified for PENDING status
- [x] award_nft() modified for coin distribution
- [x] Role-based access control on all routes
- [x] Error handling with try/except blocks
- [x] Flash messages for user feedback
- [x] Database commit/rollback properly handled
- [x] AuditLog entries for all critical actions

### Frontend (HTML/Jinja2)
- [x] bank_approvals.html created (approval dashboard)
- [x] request_center.html created (lecturer dashboard)
- [x] request_coins.html created (coin request form)
- [x] create_competition.html enhanced (coin reward fields)
- [x] lecturer_dashboard.html updated (Request Center link)
- [x] bank_dashboard.html updated (Approvals tab)
- [x] Status badges styled (PENDING/APPROVED/REJECTED)
- [x] Responsive design maintained
- [x] Empty states handled
- [x] Form validation (required fields, min values)

### Database
- [x] Migration script created (migrate_approval_system.py)
- [x] CoinRequest table schema defined
- [x] Competition table columns added (9 new fields)
- [x] Foreign key relationships correct
- [x] Default values set appropriately
- [x] Indexes added where needed (status fields)

## 🔍 Pre-Deployment Testing

### Unit Tests (Manual)
- [ ] CoinRequest model CRUD operations
- [ ] Competition model approval fields
- [ ] Route access control (role checks)
- [ ] Form validation (empty fields, negative amounts)
- [ ] Status transitions (PENDING → APPROVED/REJECTED)

### Integration Tests (Manual)
- [ ] Complete coin request flow (submit → approve → use)
- [ ] Complete competition flow (create → approve → award)
- [ ] Coin distribution during NFT award
- [ ] coin_pool decrementation
- [ ] Blockchain transaction creation
- [ ] AuditLog entry creation

### UI/UX Tests
- [ ] Request Center displays data correctly
- [ ] Bank Approvals page loads without error
- [ ] Forms submit successfully
- [ ] Status badges show correct colors
- [ ] Approve/Reject buttons functional
- [ ] Flash messages appear
- [ ] Empty states display properly
- [ ] Mobile responsive (test on phone/tablet)

### Edge Cases
- [ ] Approve already approved request (should prevent)
- [ ] Award with insufficient coin_pool (should error)
- [ ] Submit form with negative amounts (should validate)
- [ ] Access routes without login (should redirect)
- [ ] Access routes with wrong role (should redirect)
- [ ] Very long text in purpose/notes (should truncate/scroll)
- [ ] Special characters in text fields (should sanitize)

## 📋 Database Migration Checklist

### Pre-Migration
- [ ] Backup production database
  ```bash
  pg_dump $DATABASE_URL > backup_$(date +%Y%m%d_%H%M%S).sql
  ```
- [ ] Test migration on local database first
- [ ] Verify migration script runs without errors
- [ ] Check existing data not corrupted

### Migration Execution
- [ ] Stop application (if downtime acceptable)
- [ ] Run migration script
  ```bash
  python migrate_approval_system.py
  ```
- [ ] Verify CoinRequest table created
- [ ] Verify Competition columns added
- [ ] Check existing competitions updated
- [ ] Review AuditLog entry created
- [ ] Restart application

### Post-Migration
- [ ] Check all tables accessible
- [ ] Query CoinRequest table successfully
- [ ] Query Competition table with new columns
- [ ] Existing data intact (no data loss)
- [ ] Foreign keys working
- [ ] Application starts without errors

## 🚀 Deployment Checklist

### Pre-Deployment
- [ ] Code reviewed by team member (if applicable)
- [ ] All TODO/FIXME comments addressed
- [ ] Debug mode disabled (`app.debug = False`)
- [ ] Environment variables set correctly
- [ ] requirements.txt updated (no new dependencies)
- [ ] .gitignore includes sensitive files
- [ ] Commit all changes
  ```bash
  git add .
  git commit -m "feat: Add coin request and competition approval system"
  ```

### Vercel Deployment
- [ ] Push to main branch
  ```bash
  git push origin main
  ```
- [ ] Vercel auto-deploys (wait for build)
- [ ] Check build logs for errors
- [ ] Deployment status: Success
- [ ] Production URL accessible

### Post-Deployment Verification
- [ ] Application loads without 500 errors
- [ ] Login works (test with bank, lecturer, student)
- [ ] Lecturer can access Request Center
- [ ] Bank can access Bank Approvals
- [ ] Forms submit successfully
- [ ] Database writes working (submit request)
- [ ] Database reads working (view requests)
- [ ] Static files loading (CSS, JS)
- [ ] No console errors (check browser DevTools)

## 🧪 Functional Testing (Production)

### Test User Credentials
```
Bank Account:
- Username: [CREATE_OR_USE_EXISTING]
- Password: [SET_SECURE_PASSWORD]

Lecturer Account:
- Username: [CREATE_OR_USE_EXISTING]
- Password: [SET_SECURE_PASSWORD]

Student Account:
- Username: [CREATE_OR_USE_EXISTING]
- Password: [SET_SECURE_PASSWORD]
```

### Test Scenario 1: Coin Request Flow
1. [ ] Login as lecturer
2. [ ] Navigate to Request Center
3. [ ] Click "Request Coins"
4. [ ] Fill form: 500 MET, REWARD type, purpose
5. [ ] Submit request
6. [ ] Verify success message
7. [ ] See request in "My Coin Requests" with PENDING status
8. [ ] Logout
9. [ ] Login as bank
10. [ ] Navigate to Bank Approvals
11. [ ] See pending request
12. [ ] Click "Approve" (add optional notes)
13. [ ] Verify success message
14. [ ] Request status changed to APPROVED
15. [ ] Logout
16. [ ] Login as lecturer
17. [ ] Check Request Center shows APPROVED status

### Test Scenario 2: Competition Creation & Approval
1. [ ] Login as lecturer (with approved coins)
2. [ ] Navigate to Create Competition
3. [ ] Fill form:
   - Name: "Test Hackathon"
   - Type: Technical
   - Dates: Future dates
   - coin_pool: 300
   - Rewards: 150/100/50
4. [ ] Submit competition
5. [ ] Verify PENDING status in Request Center
6. [ ] Logout
7. [ ] Login as bank
8. [ ] Navigate to Bank Approvals
9. [ ] See pending competition
10. [ ] Review coin rewards breakdown
11. [ ] Click "Approve"
12. [ ] Verify success message
13. [ ] Logout
14. [ ] Login as lecturer
15. [ ] Check competition now ACTIVE
16. [ ] "Award Winners" button visible

### Test Scenario 3: NFT Award with Coins
1. [ ] Login as lecturer
2. [ ] Navigate to approved competition
3. [ ] Click "Award Winners"
4. [ ] Select student from dropdown
5. [ ] Choose "First Place"
6. [ ] Submit
7. [ ] Verify success message
8. [ ] Competition coin_pool reduced (300 → 150)
9. [ ] Logout
10. [ ] Login as student
11. [ ] Check NFT collection shows new badge
12. [ ] Check wallet balance increased by 150
13. [ ] Check transaction history shows REWARD

### Test Scenario 4: Rejection Flow
1. [ ] Login as lecturer
2. [ ] Submit another coin request
3. [ ] Logout
4. [ ] Login as bank
5. [ ] Navigate to Bank Approvals
6. [ ] Add rejection notes
7. [ ] Click "Reject"
8. [ ] Verify warning message
9. [ ] Request status → REJECTED
10. [ ] Logout
11. [ ] Login as lecturer
12. [ ] Check Request Center shows REJECTED with notes

## 🐛 Error Scenarios to Test

- [ ] Submit form with empty fields (should show validation error)
- [ ] Submit coin request with 0 or negative amount (should validate)
- [ ] Try to approve same request twice (should handle gracefully)
- [ ] Award NFT when coin_pool = 0 (should error)
- [ ] Award NFT to non-existent student (should error)
- [ ] Access /bank-approvals as student (should redirect)
- [ ] Access /request-center as student (should redirect)
- [ ] Create competition with invalid dates (end < start)
- [ ] Create competition with rewards > coin_pool (should warn)

## 📊 Performance Checks

- [ ] Request Center page loads < 2 seconds
- [ ] Bank Approvals page loads < 2 seconds
- [ ] Form submission responds < 1 second
- [ ] NFT award (with blockchain) completes < 3 seconds
- [ ] No database connection errors
- [ ] No memory leaks (check server logs)
- [ ] CSS/JS files cached properly

## 🔐 Security Verification

- [ ] All routes have @login_required decorator
- [ ] Role checks prevent unauthorized access
- [ ] SQL injection prevented (using SQLAlchemy ORM)
- [ ] XSS prevented (Jinja2 auto-escaping)
- [ ] CSRF protection enabled
- [ ] Sensitive data not in logs
- [ ] Password hashing working (Werkzeug)
- [ ] Session management secure

## 📝 Documentation Checklist

- [x] APPROVAL_SYSTEM_SUMMARY.md created
- [x] APPROVAL_SYSTEM_TESTING.md created
- [x] APPROVAL_SYSTEM_FLOW.md created
- [x] DEPLOYMENT_CHECKLIST.md created (this file)
- [ ] README.md updated with new features
- [ ] PROJECT_OVERVIEW_AND_LOGIN_GUIDE.md updated
- [ ] Code comments complete
- [ ] Docstrings on new functions
- [ ] Environment variables documented

## 🎯 Go-Live Criteria

### Must Have (Blockers)
- [ ] All backend routes functional
- [ ] All frontend pages render correctly
- [ ] Database migration successful
- [ ] No critical bugs in main flows
- [ ] User authentication working
- [ ] Core workflows (request → approve → award) working

### Should Have
- [ ] All test scenarios pass
- [ ] Error handling comprehensive
- [ ] Flash messages clear and helpful
- [ ] Mobile responsive
- [ ] Performance acceptable (< 3s page loads)
- [ ] Security checks passed

### Nice to Have
- [ ] Edge cases handled
- [ ] Empty states polished
- [ ] Animations smooth
- [ ] Accessibility (ARIA labels)
- [ ] Browser compatibility (Chrome, Firefox, Safari)

## 🚨 Rollback Plan

If critical issues found after deployment:

### Immediate Actions
1. [ ] Announce issue to users (WhatsApp/email)
2. [ ] Revert Git commit
   ```bash
   git revert HEAD
   git push origin main
   ```
3. [ ] Wait for Vercel auto-deploy
4. [ ] Verify old version working

### Database Rollback (if needed)
1. [ ] Stop application
2. [ ] Restore database backup
   ```bash
   psql $DATABASE_URL < backup_YYYYMMDD_HHMMSS.sql
   ```
3. [ ] Restart application
4. [ ] Verify data restored

### Communication
- [ ] Notify users of rollback
- [ ] Explain issue briefly
- [ ] Set timeline for fixes
- [ ] Update status page (if applicable)

## 📞 Support Plan

### Monitoring (First 24 Hours)
- [ ] Check error logs every hour
- [ ] Monitor user feedback channels
- [ ] Track database query performance
- [ ] Watch for unusual activity

### Issue Response
- **Critical (app down):** Respond in 15 minutes
- **High (feature broken):** Respond in 1 hour
- **Medium (UI issue):** Respond in 4 hours
- **Low (minor bug):** Respond next day

### Contact Information
- **Developer:** [Your Name/Team]
- **Email:** [support@campuscoin.com]
- **Phone:** [Emergency contact]
- **Slack/Discord:** [#engineering channel]

## ✨ Post-Launch Activities

### Day 1
- [ ] Monitor errors closely
- [ ] Fix any critical bugs
- [ ] Gather user feedback
- [ ] Update documentation if needed

### Week 1
- [ ] Analyze usage metrics
  - How many coin requests submitted?
  - Average approval time?
  - How many competitions created?
  - How many NFTs awarded with coins?
- [ ] Collect user testimonials
- [ ] Address minor bugs
- [ ] Plan improvements

### Month 1
- [ ] Review feature adoption
- [ ] Optimize slow queries
- [ ] Add enhancements based on feedback
- [ ] Update training materials

## 📈 Success Metrics

### Quantitative
- **Target:** 80%+ lecturers use coin request feature
- **Target:** 90%+ approval rate for valid requests
- **Target:** 50+ competitions created in first month
- **Target:** 200+ NFTs awarded with coin rewards
- **Target:** < 2% error rate on submissions
- **Target:** < 1 hour average approval time

### Qualitative
- Users find interface intuitive
- Bank approval process efficient
- Lecturers satisfied with workflow
- Students enjoy NFT + coin rewards
- No major complaints in first week

## 🎉 Go/No-Go Decision

### Final Checks Before Launch
1. [ ] All "Must Have" criteria met
2. [ ] Database backup completed
3. [ ] Rollback plan tested
4. [ ] Support team ready
5. [ ] Monitoring tools configured
6. [ ] Stakeholders informed

### Decision
- [ ] **GO** - Ready to deploy
- [ ] **NO-GO** - Issues to resolve:
  ```
  Issue 1: [Description]
  Issue 2: [Description]
  ```

### Sign-Off
- **Developer:** _________________ Date: _______
- **QA/Tester:** _________________ Date: _______
- **Product Owner:** _____________ Date: _______

---

**Deployment Date:** ______________  
**Version:** 2.0 (Approval System)  
**Status:** [ ] Checklist In Progress  [ ] Ready to Deploy  [ ] Deployed
