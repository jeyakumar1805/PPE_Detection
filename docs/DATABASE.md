# Database Schema

## Collections

### violations

The core business entity — compliance breaches that require operator attention.

**Fields:**
```javascript
{
  _id: ObjectId,
  violation_id: UUID,                    // Unique external identifier
  schema_version: "1.0",
  camera_id: String,                     // e.g., "camera-01"
  camera_name: String,                   // e.g., "Assembly Line - Entrance"
  timestamp: ISODate,                    // When the violation was detected
  violation_type: String,                // e.g., "No Hard Hat", "Fall Detected"
  detected_classes: [String],            // All detections in that frame
  confidence: Number,                    // 0.0 to 1.0
  severity: "high" | "medium" | "low",   // Computed from violation_type
  bounding_boxes: [{                     // Optional, for visualization
    class: String,
    x: Number,
    y: Number,
    width: Number,
    height: Number,
    confidence: Number
  }],
  image_path: String,                    // Relative path: "camera-01/2026-07-23/uuid.jpg"
  status: "open" | "acknowledged" | "resolved",
  acknowledged_by: UUID | null,          // User who acknowledged this
  acknowledged_at: ISODate | null,
  remarks: String | null,                // Operator notes
  created_at: ISODate,
  updated_at: ISODate
}
```

**Indexes:**
```javascript
// Composite: camera + recency
db.violations.createIndex({ camera_id: 1, timestamp: -1 })

// Status filtering
db.violations.createIndex({ status: 1 })

// Type-based analytics
db.violations.createIndex({ violation_type: 1 })

// Unique identifier
db.violations.createIndex({ violation_id: 1 }, { unique: true })
```

**Sample document:**
```javascript
{
  _id: ObjectId("65f7a1b2c3d4e5f6g7h8i9j0"),
  violation_id: "550e8400-e29b-41d4-a716-446655440001",
  schema_version: "1.0",
  camera_id: "camera-01",
  camera_name: "Assembly Line - Entrance",
  timestamp: ISODate("2026-07-23T10:30:00Z"),
  violation_type: "No Hard Hat",
  detected_classes: ["Person", "No Hard Hat", "No Vest"],
  confidence: 0.95,
  severity: "high",
  bounding_boxes: [
    {
      class: "No Hard Hat",
      x: 130,
      y: 85,
      width: 40,
      height: 40,
      confidence: 0.95
    }
  ],
  image_path: "camera-01/2026-07-23/550e8400-e29b-41d4-a716-446655440001.jpg",
  status: "open",
  acknowledged_by: null,
  acknowledged_at: null,
  remarks: null,
  created_at: ISODate("2026-07-23T10:30:05Z"),
  updated_at: ISODate("2026-07-23T10:30:05Z")
}
```

---

### detections

Raw detection log from the AI model. High volume, ephemeral. Optional persistence.

**Fields:**
```javascript
{
  _id: ObjectId,
  camera_id: String,
  timestamp: ISODate,
  detections: [{
    class: String,
    confidence: Number,
    bounding_box: {
      x: Number,
      y: Number,
      width: Number,
      height: Number
    }
  }],
  schema_version: "1.0"
}
```

**Indexes:**
```javascript
// Time-based queries
db.detections.createIndex({ timestamp: -1 })

// TTL: auto-delete after 30 days (configurable)
db.detections.createIndex(
  { created_at: 1 },
  { expireAfterSeconds: 2592000 }  // 30 days * 86400 seconds
)
```

---

### cameras

Camera/feed registry and live status tracking.

**Fields:**
```javascript
{
  _id: ObjectId,
  camera_id: String,                     // Unique camera identifier
  name: String,                          // Human-readable name
  location: String,                      // Physical location
  stream_url: String | null,             // RTMP/HTTP stream URL (future)
  status: "online" | "offline" | "error",
  last_heartbeat: ISODate,               // Last successful detection
  created_at: ISODate
}
```

**Indexes:**
```javascript
db.cameras.createIndex({ camera_id: 1 }, { unique: true })
```

**Sample:**
```javascript
{
  _id: ObjectId("65f7a1b2c3d4e5f6g7h8i9j1"),
  camera_id: "camera-01",
  name: "Assembly Line - Entrance",
  location: "Building A, Floor 1",
  stream_url: "rtmp://internal-stream.local/live/camera-01",
  status: "online",
  last_heartbeat: ISODate("2026-07-23T14:35:12Z"),
  created_at: ISODate("2026-07-20T08:00:00Z")
}
```

---

### settings

System-wide configuration. Single document pattern or key-value pairs.

**Fields:**
```javascript
{
  _id: ObjectId,
  key: String,  // e.g., "compliance_rules"
  value: {
    required_ppe: [String],              // e.g., ["Hard Hat", "Safety Vest"]
    violation_confidence_threshold: Number,  // 0.0 to 1.0, default 0.75
    detection_retention_days: Number     // auto-cleanup policy, default 30
  },
  updated_at: ISODate
}
```

**Sample:**
```javascript
{
  _id: ObjectId("65f7a1b2c3d4e5f6g7h8i9j2"),
  key: "compliance_rules",
  value: {
    required_ppe: ["Hard Hat", "Safety Vest"],
    violation_confidence_threshold: 0.75,
    detection_retention_days: 30
  },
  updated_at: ISODate("2026-07-23T12:00:00Z")
}
```

---

### reports

Generated report metadata (not the file itself).

**Fields:**
```javascript
{
  _id: ObjectId,
  report_id: UUID,
  generated_by: UUID,                    // User ID
  date_range: {
    from: ISODate,
    to: ISODate
  },
  format: "csv" | "pdf",
  file_path: String | null,              // "reports/uuid.csv"
  status: "processing" | "completed" | "failed",
  error_message: String | null,
  created_at: ISODate
}
```

**Indexes:**
```javascript
db.reports.createIndex({ report_id: 1 }, { unique: true })
db.reports.createIndex({ created_at: -1 })
```

---

### users

User accounts and authentication.

**Fields:**
```javascript
{
  _id: ObjectId,
  user_id: UUID,
  username: String,
  email: String,                         // EmailStr (validated)
  hashed_password: String,               // bcrypt hash
  role: String,                          // "operator", "admin", "supervisor" (future)
  is_active: Boolean,
  created_at: ISODate
}
```

**Indexes:**
```javascript
db.users.createIndex({ username: 1 }, { unique: true })
db.users.createIndex({ email: 1 }, { unique: true })
```

**Security notes:**
- Passwords are never stored in plain text
- Hashed with bcrypt (10+ rounds)
- Never returned in API responses
- Session management via JWT (stateless)

---

## Aggregation Pipelines

### Violations by type (for stats dashboard)

```javascript
db.violations.aggregate([
  {
    $match: {
      timestamp: {
        $gte: ISODate("2026-07-23T00:00:00Z"),
        $lte: ISODate("2026-07-23T23:59:59Z")
      }
    }
  },
  {
    $group: {
      _id: "$violation_type",
      count: { $sum: 1 }
    }
  },
  {
    $sort: { count: -1 }
  }
])
```

Returns: `[{ _id: "No Hard Hat", count: 5 }, { _id: "No Vest", count: 3 }, ...]`

### Compliance percentage (today)

```javascript
// Total violations today
const totalToday = db.violations.countDocuments({
  timestamp: {
    $gte: today_start,
    $lte: now
  }
})

// Estimated compliance = (frames checked - violations) / frames checked
// In mock mode, estimate from detection count; in real mode, track this explicitly
```

---

## Migration Strategy

### Backward Compatibility

When adding new fields to violations:

1. **Add field as optional** in Pydantic model
2. **Existing documents** naturally lack it; queries filter with `exists: false` if needed
3. **Migration (optional):** `db.violations.updateMany({}, {$set: {newfield: defaultValue}})`

### Forward Compatibility

If `schema_version` increments:

1. Both v1.0 and v2.0 detection sources coexist
2. API accepts both versions
3. Rules engine is versioned: `evaluate_v1()`, `evaluate_v2()`
4. Gradual migration: detections gradually shift to v2.0

---

## Querying Best Practices

### Pagination
```javascript
// Get page 2 of 20 items, sorted newest first
db.violations
  .find({})
  .sort({ timestamp: -1 })
  .skip(20)
  .limit(20)
```

### Time range
```javascript
// All violations in the last 7 days
const sevenDaysAgo = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)
db.violations.find({
  timestamp: { $gte: sevenDaysAgo }
})
```

### Multiple filters
```javascript
// High-severity violations from camera-01, still open
db.violations.find({
  camera_id: "camera-01",
  severity: "high",
  status: "open"
})
```

---

## Connection String Examples

**Local development:**
```
mongodb://localhost:27017/ppe_safety_db
```

**MongoDB Atlas:**
```
mongodb+srv://user:password@cluster0.xxxxx.mongodb.net/ppe_safety_db
```

**Self-hosted with auth:**
```
mongodb://user:password@192.168.1.100:27017/ppe_safety_db?authSource=admin
```

**Docker Compose internal:**
```
mongodb://mongodb:27017/ppe_safety_db
```

---

## Backup & Recovery

**Backup all collections:**
```bash
mongodump --uri="mongodb://localhost:27017/ppe_safety_db" --out=./backups
```

**Restore:**
```bash
mongorestore --uri="mongodb://localhost:27017" ./backups
```

**Selective backup (violations only):**
```bash
mongodump --uri="mongodb://localhost:27017/ppe_safety_db" \
  --collection=violations \
  --out=./backups
```

**Point-in-time restore** (MongoDB Atlas only):
Available in Atlas console; select date/time and restore to new cluster.

---

## Monitoring Queries

**Collection sizes:**
```javascript
db.violations.stats().size        // Bytes
db.violations.countDocuments()   // Document count
```

**Index status:**
```javascript
db.violations.getIndexes()       // All indexes
db.violations.aggregate([{ $indexStats: {} }])  // Detailed index usage
```

**Slow queries:**
Enable profiling and check `system.profile` collection.

---

*Last updated: July 2026*
