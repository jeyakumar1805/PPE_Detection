# API Specification

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All endpoints (except `/auth/login`) require a JWT bearer token in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

## Standard Error Response

All errors follow this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": {}
  }
}
```

HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad request (validation error)
- `401`: Unauthorized (no/invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not found
- `500`: Server error

## Authentication Endpoints

### POST /auth/login

Authenticate with username and password, get a JWT access token.

**Request:**
```json
{
  "username": "operator",
  "password": "operator123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 28800
}
```

**Error (401):**
```json
{
  "detail": "Invalid username or password"
}
```

### GET /auth/me

Get the current authenticated user's profile.

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200):**
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "operator",
  "email": "operator@example.com",
  "role": "operator",
  "is_active": true
}
```

---

## Live Detection Endpoints

### GET /live

Get the latest detection frame (REST fallback for non-WS clients).

**Query Parameters:**
- `camera_id` (optional): specific camera ID

**Response (200):**
```json
{
  "schema_version": "1.0",
  "camera_id": "camera-01",
  "timestamp": "2026-07-23T14:30:00+00:00",
  "detections": [
    {
      "class": "Person",
      "confidence": 0.98,
      "bounding_box": {"x": 120, "y": 80, "width": 90, "height": 180}
    },
    {
      "class": "No Hard Hat",
      "confidence": 0.95,
      "bounding_box": {"x": 130, "y": 85, "width": 40, "height": 40}
    }
  ]
}
```

### WS /ws/live

Connect via WebSocket for real-time detection streaming.

**Protocol:**
```javascript
// Client-side
const ws = new WebSocket("ws://localhost:8000/ws/live");

ws.onmessage = (event) => {
  const frame = JSON.parse(event.data);
  console.log("Detection frame:", frame);
};
```

**Frame format:** Same as `GET /live` response, pushed continuously.

---

## Violation Endpoints

### GET /violations

List violations with pagination and filtering.

**Query Parameters:**
- `page` (int, default: 1): page number
- `page_size` (int, default: 20, max: 100)
- `camera_id` (string, optional): filter by camera
- `status` (string, optional): open | acknowledged | resolved
- `violation_type` (string, optional): violation class name
- `from_date` (ISO8601, optional): start of time range
- `to_date` (ISO8601, optional): end of time range

**Response (200):**
```json
{
  "items": [
    {
      "violation_id": "550e8400-e29b-41d4-a716-446655440001",
      "camera_id": "camera-01",
      "camera_name": "Assembly Line - Entrance",
      "timestamp": "2026-07-23T10:30:00+00:00",
      "violation_type": "No Hard Hat",
      "detected_classes": ["Person", "No Hard Hat", "No Vest"],
      "confidence": 0.95,
      "severity": "high",
      "bounding_boxes": [
        {"class": "No Hard Hat", "x": 130, "y": 85, "width": 40, "height": 40, "confidence": 0.95}
      ],
      "image_path": "camera-01/2026-07-23/550e8400.jpg",
      "image_url": "/static/violations/camera-01/2026-07-23/550e8400.jpg",
      "status": "open",
      "acknowledged_by": null,
      "acknowledged_at": null,
      "remarks": null,
      "created_at": "2026-07-23T10:30:05+00:00",
      "updated_at": "2026-07-23T10:30:05+00:00"
    }
  ],
  "total": 42,
  "page": 1,
  "page_size": 20
}
```

### GET /violations/{violation_id}

Get a single violation by ID.

**Response (200):** Full violation object (see schema above).

**Error (404):**
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Violation ... not found"
  }
}
```

### PATCH /violations/{violation_id}

Update a violation's status and remarks.

**Request:**
```json
{
  "status": "acknowledged",
  "remarks": "Worker informed about missing hard hat"
}
```

(Either or both fields required.)

**Response (200):** Updated violation object.

---

## Analytics Endpoints

### GET /stats

Get aggregate statistics for dashboard.

**Query Parameters:**
- `days` (int, default: 7): trend window

**Response (200):**
```json
{
  "total_violations_today": 3,
  "compliance_pct": 94.5,
  "by_type": {
    "No Hard Hat": 2,
    "No Vest": 1
  },
  "window_days": 7
}
```

### GET /cameras

List all cameras and their live status.

**Response (200):**
```json
[
  {
    "camera_id": "camera-01",
    "name": "Assembly Line - Entrance",
    "location": "Building A, Floor 1",
    "status": "online",
    "last_heartbeat": "2026-07-23T14:35:12+00:00"
  },
  {
    "camera_id": "camera-02",
    "name": "Warehouse Loading Bay",
    "location": "Building B, Ground Floor",
    "status": "offline",
    "last_heartbeat": "2026-07-23T14:30:00+00:00"
  }
]
```

### GET /system

Check backend health and configuration.

**Response (200):**
```json
{
  "status": "healthy",
  "db_status": "healthy",
  "detection_source_mode": "mock",
  "storage_backend": "local",
  "uptime_seconds": 3600.5
}
```

---

## History Endpoint

### GET /history

Same as `/violations` (paginated, filterable), kept separate conceptually for historical queries.

**Query Parameters:** Same as `/violations`.

**Response (200):** Same schema as `/violations`.

---

## Configuration Endpoints

### GET /settings

Retrieve current compliance rules and configuration.

**Response (200):**
```json
{
  "required_ppe": ["Hard Hat", "Safety Vest"],
  "violation_confidence_threshold": 0.75,
  "detection_retention_days": 30
}
```

### PUT /settings

Update compliance rules (operator role required).

**Request:**
```json
{
  "required_ppe": ["Hard Hat", "Safety Vest", "Gloves"],
  "violation_confidence_threshold": 0.80,
  "detection_retention_days": 45
}
```

**Response (200):** Updated settings.

---

## Report Endpoints

### POST /report

Initiate report generation for a date range.

**Request:**
```json
{
  "from_date": "2026-07-01T00:00:00+00:00",
  "to_date": "2026-07-31T23:59:59+00:00",
  "format": "csv"
}
```

**Response (200):**
```json
{
  "report_id": "550e8400-e29b-41d4-a716-446655440002",
  "status": "processing"
}
```

### GET /report/{report_id}

Check report status and get download link.

**Response (200):**
```json
{
  "report_id": "550e8400-e29b-41d4-a716-446655440002",
  "status": "completed",
  "download_url": "/static/reports/550e8400.csv"
}
```

---

## Export Endpoints

### GET /export

Stream violations as CSV for a date range.

**Query Parameters:**
- `from_date` (ISO8601, optional)
- `to_date` (ISO8601, optional)

**Response (200):**
```
violation_id,camera_id,timestamp,violation_type,severity,confidence,status
550e8400-e29b-41d4-a716-446655440001,camera-01,2026-07-23T10:30:00,No Hard Hat,high,0.95,open
550e8400-e29b-41d4-a716-446655440002,camera-02,2026-07-23T11:15:00,No Vest,medium,0.92,resolved
```

**Content-Type:** `text/csv`

---

## Detection Frame Schema (v1.0)

All detection frames (WebSocket, `/live` endpoint) conform to this schema:

```typescript
interface DetectionFrame {
  schema_version: "1.0";
  camera_id: string;
  timestamp: ISO8601;
  detections: {
    class: string;  // e.g., "Person", "No Hard Hat", "Fall Detected"
    confidence: number;  // 0.0 to 1.0
    bounding_box?: {
      x: number;
      y: number;
      width: number;
      height: number;
    };
  }[];
}
```

---

## Pagination & Filtering

**Pagination:**
- All list endpoints support `page` and `page_size` query params
- Response includes `total` (total matching records) and `page`/`page_size`
- Default: page 1, size 20; max size: 100

**Filtering:**
- Filters are ANDed together
- `from_date` and `to_date` define an inclusive range
- Unknown filter fields are silently ignored

**Sorting:**
- Default: newest first (`timestamp DESC`)
- No custom sort parameters yet; future enhancement

---

## Rate Limiting & Backpressure

Not yet implemented. Future production checklist.

---

## Versioning

API version: `v1` (in all URLs).

When breaking changes are needed, new routes `/api/v2/*` will coexist with v1.

---

## Code Examples

### cURL

**Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"operator","password":"operator123"}'
```

**List violations:**
```bash
curl http://localhost:8000/api/v1/violations \
  -H "Authorization: Bearer <token>"
```

**Update violation:**
```bash
curl -X PATCH http://localhost:8000/api/v1/violations/550e8400-e29b-41d4-a716-446655440001 \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"status":"acknowledged","remarks":"Checked"}'
```

### Python (Requests)

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Login
response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"username": "operator", "password": "operator123"}
)
token = response.json()["access_token"]

headers = {"Authorization": f"Bearer {token}"}

# Get stats
stats = requests.get(f"{BASE_URL}/stats", headers=headers).json()
print(f"Violations today: {stats['total_violations_today']}")

# List violations
violations = requests.get(
    f"{BASE_URL}/violations",
    params={"page": 1, "page_size": 10, "status": "open"},
    headers=headers
).json()
```

### JavaScript (Fetch)

```javascript
const BASE_URL = "http://localhost:8000/api/v1";

async function login(username, password) {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password })
  });
  return res.json();
}

async function listViolations(token, page = 1) {
  const res = await fetch(`${BASE_URL}/violations?page=${page}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return res.json();
}
```

---

*Last updated: July 2026*
