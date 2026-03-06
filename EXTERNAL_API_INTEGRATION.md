# 🌐 EcoStork Token External API Integration Guide

**For External Websites & Conservation Platforms**  
**Last Updated:** March 6, 2026  
**API Version:** 1.0  
**Base URL:** https://campus-coin-kohl.vercel.app

---

## 📋 Overview

This API allows **external conservation platforms** (wildlife monitoring systems, eco-tourism apps, citizen science platforms) to request EcoStork Token rewards for users who participate in conservation activities.

**Use Cases:**
- 🦅 Wildlife sighting reporting apps
- 📸 Bird photography contest platforms
- 🌳 Tree planting tracking systems
- 🚯 Cleanup drive management tools
- 🎓 Conservation education platforms

---

## 🔐 Authentication

### Step 1: Request API Key

Contact EcoStork Token Blockchain Centre at:
- **Email:** admin@ecostork.org
- **WhatsApp:** +91 8080053822 (Chirag Modi - Admin)

Provide:
1. Your organization name
2. Platform/app description
3. Website URL
4. Expected token request volume/month

You'll receive:
```json
{
  "api_key": "ecostork_live_abc123xyz789...",
  "api_secret": "secret_def456uvw012...",
  "department": "forest_department"
}
```

**Departments:**
- `forest_department` - For wildlife/habitat monitoring apps
- `municipal_corporation` - For urban conservation/cleanup apps
- `research_department` - For academic/citizen science platforms

---

## 🚀 API Endpoints

### 1. Request Token Reward for User

**Endpoint:** `POST /api/rewards/request`

**Description:** Submit a token reward request for a specific user. The request will be sent to the assigned Forest Officer department for approval. Once approved, tokens are automatically transferred to the user's wallet.

**Headers:**
```http
Content-Type: application/json
X-API-Key: your_api_key_here
X-API-Secret: your_api_secret_here
```

**Request Body:**
```json
{
  "user_identifier": "rajesh.kumar@email.com",
  "user_identifier_type": "email",
  "activity_type": "wildlife_sighting",
  "activity_description": "Reported painted stork nest with 4 eggs at Kokkare Bellur Lake, coordinates: 12.5945°N, 76.1234°E",
  "token_amount": 50,
  "evidence_url": "https://yourplatform.com/sighting/12345",
  "evidence_type": "photo",
  "timestamp": "2026-03-06T14:30:00Z",
  "location": {
    "latitude": 12.5945,
    "longitude": 76.1234,
    "name": "Kokkare Bellur Lake"
  },
  "metadata": {
    "platform": "BirdWatch India",
    "sighting_id": "BW-12345",
    "species": "Painted Stork",
    "confidence_score": 0.95
  }
}
```

**Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `user_identifier` | string | ✅ | User's email, phone, or username in EcoStork system |
| `user_identifier_type` | string | ✅ | `email`, `mobile`, or `username` |
| `activity_type` | string | ✅ | See [Activity Types](#activity-types) below |
| `activity_description` | string | ✅ | Detailed description (50-500 chars) |
| `token_amount` | integer | ✅ | Token amount (1-200 MET) |
| `evidence_url` | string | ⚠️ | Optional but recommended: Photo/video proof URL |
| `evidence_type` | string | ⚠️ | `photo`, `video`, `document`, `gps_track` |
| `timestamp` | string | ✅ | ISO 8601 format activity timestamp |
| `location` | object | ⚠️ | GPS coordinates (recommended for verification) |
| `metadata` | object | ⚠️ | Additional platform-specific data |

**Response Success (200 OK):**
```json
{
  "status": "success",
  "request_id": "REQ-2026030601234",
  "message": "Reward request submitted successfully",
  "approval_status": "pending",
  "assigned_to": "Forest Department - Wildlife Officer",
  "estimated_approval_time": "2-24 hours",
  "tracking_url": "https://campus-coin-kohl.vercel.app/api/rewards/track/REQ-2026030601234",
  "user": {
    "username": "Rajesh Kumar",
    "current_balance": 120
  },
  "request_details": {
    "token_amount": 50,
    "activity_type": "wildlife_sighting",
    "submitted_at": "2026-03-06T14:30:05Z"
  }
}
```

**Response Error (400/401/422):**
```json
{
  "status": "error",
  "error_code": "USER_NOT_FOUND",
  "message": "User with email rajesh.kumar@email.com not found in EcoStork system",
  "suggestion": "Ask user to register at https://campus-coin-kohl.vercel.app/register",
  "timestamp": "2026-03-06T14:30:05Z"
}
```

---

### 2. Check Request Status

**Endpoint:** `GET /api/rewards/track/{request_id}`

**Headers:**
```http
X-API-Key: your_api_key_here
```

**Response:**
```json
{
  "request_id": "REQ-2026030601234",
  "status": "approved",
  "submitted_at": "2026-03-06T14:30:00Z",
  "approved_at": "2026-03-06T16:45:00Z",
  "approved_by": "Wildlife Officer",
  "token_amount": 50,
  "transaction_hash": "0x7d8f6e5a4b3c2d1e0f9g8h7i6j5k4l3m2n1o0p",
  "user": {
    "username": "Rajesh Kumar",
    "new_balance": 170
  },
  "activity": {
    "type": "wildlife_sighting",
    "description": "Reported painted stork nest..."
  }
}
```

**Status Values:**
- `pending` - Awaiting Forest Officer review
- `approved` - Approved and tokens transferred
- `rejected` - Request denied (see `rejection_reason`)
- `insufficient_funds` - Blockchain Centre has insufficient reserve

---

### 3. Bulk Request Submission

**Endpoint:** `POST /api/rewards/bulk`

**Description:** Submit multiple reward requests in one API call (max 50 requests per call).

**Request Body:**
```json
{
  "requests": [
    {
      "user_identifier": "rajesh@email.com",
      "user_identifier_type": "email",
      "activity_type": "wildlife_sighting",
      "activity_description": "Painted stork sighting",
      "token_amount": 30,
      "timestamp": "2026-03-06T10:00:00Z"
    },
    {
      "user_identifier": "priya@email.com",
      "user_identifier_type": "email",
      "activity_type": "cleanup_drive",
      "activity_description": "Participated in lake cleanup",
      "token_amount": 20,
      "timestamp": "2026-03-06T10:30:00Z"
    }
  ]
}
```

**Response:**
```json
{
  "status": "success",
  "total_requests": 2,
  "successful": 2,
  "failed": 0,
  "results": [
    {
      "user": "rajesh@email.com",
      "request_id": "REQ-2026030601235",
      "status": "submitted"
    },
    {
      "user": "priya@email.com",
      "request_id": "REQ-2026030601236",
      "status": "submitted"
    }
  ]
}
```

---

## 🎯 Activity Types & Recommended Rewards

### Wildlife Monitoring

| Activity Type | Token Amount | Description |
|---------------|--------------|-------------|
| `wildlife_sighting` | 30-50 MET | Report endangered species sighting with photo |
| `nest_monitoring` | 50-100 MET | Document active bird nest with GPS |
| `species_count` | 20-40 MET | Conduct bird count survey |
| `habitat_assessment` | 60-120 MET | Complete habitat health survey |

### Conservation Activities

| Activity Type | Token Amount | Description |
|---------------|--------------|-------------|
| `cleanup_drive` | 20-50 MET | Participate in cleanup event (verified attendance) |
| `tree_planting` | 10-30 MET | Plant trees (with photo proof) |
| `awareness_session` | 30-60 MET | Attend/conduct conservation workshop |
| `patrol_duty` | 50-100 MET | Complete conservation patrol shift |

### Tourism & Education

| Activity Type | Token Amount | Description |
|---------------|--------------|-------------|
| `eco_tour_guide` | 40-80 MET | Guide eco-tour (per tour) |
| `conservation_course` | 100-200 MET | Complete online conservation course |
| `photo_contest` | 50-150 MET | Win conservation photo contest |
| `blog_article` | 30-70 MET | Publish conservation article/blog |

**Guidelines:**
- Single activities: 10-50 MET
- Multi-hour commitments: 50-100 MET
- Exceptional contributions: 100-200 MET
- Admins approve amounts above 200 MET

---

## 🔄 Approval Workflow

```
External Platform
      ↓
 API Request
      ↓
EcoStork Blockchain
      ↓
Forest Officer Dashboard
      ↓
Review & Approve/Reject
      ↓
Blockchain Release Funds
      ↓
User Wallet Credited
      ↓
Webhook Notification (optional)
```

**Timeline:**
- **Urgent requests:** 15-30 minutes (working hours)
- **Standard requests:** 2-6 hours
- **Bulk requests:** 24 hours

---

## 📡 Webhooks (Optional)

Register a callback URL to receive real-time updates when your requests are approved/rejected.

**Webhook Payload:**
```json
{
  "event": "reward.approved",
  "request_id": "REQ-2026030601234",
  "user_identifier": "rajesh@email.com",
  "token_amount": 50,
  "approved_by": "Wildlife Officer",
  "approved_at": "2026-03-06T16:45:00Z",
  "transaction_hash": "0x7d8f6e5a4b3c2d1e0f9g8h7i6j5k4l3m2n1o0p",
  "blockchain_block": 1234,
  "platform": "BirdWatch India",
  "activity_id": "BW-12345"
}
```

**Webhook Events:**
- `reward.approved`
- `reward.rejected`
- `reward.pending` (if stuck >24hrs)

---

## 🚨 Error Codes

| Code | HTTP | Description | Solution |
|------|------|-------------|----------|
| `INVALID_API_KEY` | 401 | API key invalid/expired | Check credentials |
| `USER_NOT_FOUND` | 404 | User doesn't exist | Ask user to register |
| `AMOUNT_EXCEEDS_LIMIT` | 422 | Token amount > 200 | Reduce amount or contact admin |
| `DUPLICATE_REQUEST` | 409 | Request already submitted | Check request_id |
| `INSUFFICIENT_BALANCE` | 422 | Dept out of funds | Contact Blockchain Centre |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests | Max 100 req/min |
| `INVALID_ACTIVITY_TYPE` | 400 | Unknown activity type | Use valid activity type |

---

## 📊 Rate Limits

| Tier | Requests/Minute | Requests/Day | Price |
|------|----------------|--------------|-------|
| **Free** | 10 | 100 | ₹0 |
| **Basic** | 100 | 5,000 | ₹500/month |
| **Premium** | 500 | 50,000 | ₹2,000/month |
| **Enterprise** | Unlimited | Unlimited | Custom pricing |

---

## 🧪 Testing (Sandbox)

**Sandbox Base URL:** https://campus-coin-kohl.vercel.app/api/sandbox

**Test Credentials:**
```
API Key: ecostork_test_abc123
API Secret: secret_test_xyz789
```

**Test Users:**
- `test.tourist@ecostork.org` (120 MET balance)
- `test.villager@ecostork.org` (50 MET balance)

All sandbox transactions are auto-approved in 30 seconds for testing.

---

## 💻 Code Examples

### Python (requests)

```python
import requests
import json
from datetime import datetime

API_BASE = "https://campus-coin-kohl.vercel.app"
API_KEY = "your_api_key"
API_SECRET = "your_api_secret"

def request_token_reward(user_email, activity_type, description, amount):
    url = f"{API_BASE}/api/rewards/request"
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
        "X-API-Secret": API_SECRET
    }
    payload = {
        "user_identifier": user_email,
        "user_identifier_type": "email",
        "activity_type": activity_type,
        "activity_description": description,
        "token_amount": amount,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    response = requests.post(url, headers=headers, json=payload)
    return response.json()

# Example usage
result = request_token_reward(
    user_email="rajesh@email.com",
    activity_type="wildlife_sighting",
    description="Painted stork nest with 4 eggs at Kokkare Bellur Lake",
    amount=50
)

print(f"Request ID: {result['request_id']}")
print(f"Status: {result['approval_status']}")
```

### Node.js (axios)

```javascript
const axios = require('axios');

const API_BASE = 'https://campus-coin-kohl.vercel.app';
const API_KEY = 'your_api_key';
const API_SECRET = 'your_api_secret';

async function requestTokenReward(userEmail, activityType, description, amount) {
    try {
        const response = await axios.post(
            `${API_BASE}/api/rewards/request`,
            {
                user_identifier: userEmail,
                user_identifier_type: 'email',
                activity_type: activityType,
                activity_description: description,
                token_amount: amount,
                timestamp: new Date().toISOString()
            },
            {
                headers: {
                    'Content-Type': 'application/json',
                    'X-API-Key': API_KEY,
                    'X-API-Secret': API_SECRET
                }
            }
        );
        return response.data;
    } catch (error) {
        console.error('API Error:', error.response.data);
        throw error;
    }
}

// Example usage
requestTokenReward(
    'rajesh@email.com',
    'wildlife_sighting',
    'Painted stork nest with 4 eggs at Kokkare Bellur Lake',
    50
).then(result => {
    console.log('Request ID:', result.request_id);
    console.log('Status:', result.approval_status);
});
```

### cURL

```bash
curl -X POST https://campus-coin-kohl.vercel.app/api/rewards/request \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -H "X-API-Secret: your_api_secret" \
  -d '{
    "user_identifier": "rajesh@email.com",
    "user_identifier_type": "email",
    "activity_type": "wildlife_sighting",
    "activity_description": "Painted stork nest with 4 eggs",
    "token_amount": 50,
    "timestamp": "2026-03-06T14:30:00Z"
  }'
```

---

## 🤖 For AI Agents

**You are an AI agent helping external conservation platforms integrate with EcoStork Token blockchain.**

### Your Role

When a conservation platform wants to reward users with EcoStork Tokens:

1. **User Identity:** First, confirm the user is registered in EcoStork system (email/mobile/username)
2. **Activity Validation:** Verify the conservation activity is genuine and documented
3. **Token Amount:** Calculate appropriate token amount based on activity type table
4. **API Call:** Make POST request to `/api/rewards/request` endpoint
5. **Track Status:** Poll `/api/rewards/track/{request_id}` for approval status
6. **Notify User:** Inform user when tokens are approved and transferred

### Key Rules

✅ **DO:**
- Include detailed activity descriptions (50-500 chars)
- Attach evidence URLs (photos/GPS) when available
- Use appropriate activity types from predefined list
- Set reasonable token amounts (10-200 MET)
- Handle API errors gracefully with user-friendly messages

❌ **DON'T:**
- Request tokens without user consent
- Submit duplicate requests for same activity
- Exceed rate limits (100 req/min for Basic tier)
- Request amounts >200 MET without admin approval
- Include sensitive user data in metadata

### Error Handling

```python
def smart_reward_request(user, activity, amount):
    try:
        result = api.request_reward(user, activity, amount)
        return f"✅ Request submitted! Track at: {result['tracking_url']}"
    
    except UserNotFoundError:
        return "❌ User not registered. Please sign up at: https://campus-coin-kohl.vercel.app/register"
    
    except InsufficientFundsError:
        return "⏳ Department out of tokens. We've notified admins. Try again in 24 hours."
    
    except RateLimitError:
        return "⏸️ Too many requests. Please wait 60 seconds and try again."
    
    except Exception as e:
        return f"⚠️ Error: {e}. Contact support@ecostork.org"
```

### Example Conversation

**User:** "I just reported a painted stork nest on BirdWatch app. Can I get tokens?"

**AI Agent:**  
"Great conservation work! 🦩 Let me submit your token reward request...  

✅ Request submitted to Forest Department!  
📋 Request ID: REQ-2026030601234  
💰 Amount: 50 MET  
⏱️ Approval time: 2-24 hours  

You'll receive a notification when the Wildlife Officer approves it. Your tokens will appear in your EcoStork wallet at https://campus-coin-kohl.vercel.app/login"

---

## 📞 Support

**Technical Issues:**
- 📧 Email: api-support@ecostork.org
- 💬 Discord: https://discord.gg/ecostork
- 📚 Docs: https://docs.ecostork.org

**Admin Contact:**
- 👤 Chirag Modi (Blockchain Centre Admin)
- 📱 WhatsApp: +91 8080053822
- 📧 Email: chirag.modi@ecostork.org

**Emergency (System Down):**
- 🚨 Status Page: https://status.ecostork.org
- 📱 Emergency Hotline: +91 8080053822

---

## 📜 Terms & Conditions

1. **Fair Use:** API is for legitimate conservation activities only
2. **Fraud Prevention:** Fake requests result in API key revocation
3. **Data Privacy:** User data handled per GDPR/India Data Protection Act
4. **Token Value:** 100 MET = ₹50 (redeemable only at village stores)
5. **No Guarantee:** Token approvals subject to Forest Officer review
6. **Rate Limits:** Excessive use may result in throttling
7. **Changes:** API may be updated with 30-day notice

---

**Version History:**
- **v1.0** (March 2026) - Initial release for INNOTHON 2026
- **v1.1** (Planned April 2026) - Add image upload endpoint
- **v2.0** (Planned June 2026) - GraphQL support, real-time websockets

---

*Built with ❤️ for conservation at Kokkare Bellur, Karnataka, India 🇮🇳*  
*Powered by EcoStork Token Blockchain | © 2026 MIT FGC Mysore*
