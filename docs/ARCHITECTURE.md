# System Architecture

## Overview

The PPE Safety Monitoring System is designed as a **layered, event-driven architecture** with clear separation of concerns. The main principle driving all decisions is: *everything integrates via contracts, not implementations*.

## Design Principles

1. **Interface-Based Integration**: All major components (detection, storage, auth) depend on abstract interfaces, not concrete implementations. Swapping implementations requires only config changes.

2. **Single Responsibility**: Each service/repository owns one concern. Rules engine doesn't touch the database; API routes don't contain business logic.

3. **Mock-First Development**: Core functionality is mockable without external services, accelerating development and testing.

4. **Schema Versioning**: Detection frames carry a `schema_version` field, enabling backward-compatible evolution as the AI model improves.

## Layers

### 1. Presentation Layer (Frontend + Streamlit Dashboard)

**Frontend (React + Vite + Tailwind)**
- Real-time WebSocket connection for live detection frames
- Dashboard with stats, trend charts, alert feed
- Violations page with table + detail modal
- Reports page with date-range filtering and CSV export
- Login page with JWT authentication
- Settings page for compliance rule tuning

**Streamlit Dashboard**
- Analytics-focused interface
- Violation gallery (image browser)
- Compliance reports (date range analysis)
- System health monitoring
- CSV export and report generation

Both consume the same REST API and WebSocket, ensuring consistency.

### 2. API Layer (FastAPI)

**REST API (`/api/v1/*`)**
- 18 endpoints covering auth, live snapshots, violations CRUD, stats, cameras, system, settings, reports, exports
- All responses follow a standard error format: `{"error": {"code", "message", "details"}}`
- Pagination, filtering, sorting standardized across list endpoints
- Protected routes require JWT bearer tokens

**WebSocket (`/ws/live`)**
- Clients connect and receive a continuous stream of detection frames
- No auth required yet (mock stage); future: implement JWT validation
- Broadcast-only; clients don't send data
- Auto-reconnect on disconnect (client-side)

### 3. Service Layer

**DetectionSourceInterface** (core integration boundary)
- Abstract: `get_latest_frame()` and `stream_frames()`
- Current: `MockDetectionSource` generates realistic fake detections
- Future: `YOLODetectionSource` will plug in here
- Contract: every source must output the same schema version 1.0 JSON shape

**StorageServiceInterface** (cloud-ready storage)
- Abstract: `save_image()`, `get_image_url()`, `delete_image()`
- Current: `LocalStorageService` saves to `/storage/violations/{camera}/{date}/{id}.jpg`
- Future: S3/Azure/GridFS implementations only need to implement this interface

**ComplianceRulesEngine** (business logic)
- Evaluates raw detections against PPE compliance rules
- Decides which detections are violations (e.g., "No Hard Hat" + confidence > threshold = violation)
- Assigns severity levels (high/medium/low)
- Pure function: no I/O, fully testable

**AuthService**
- JWT token creation/validation using PyJWT
- Password hashing with bcrypt via passlib
- User lookup in MongoDB

### 4. Data Access Layer (MongoDB)

**Repositories** (one per collection)
- `ViolationRepository`: CRUD, filtering, stats aggregation
- `DetectionRepository`: raw log access (future)
- (Users, cameras, settings, reports repos are minimal stubs)

**Collections**
```
violations: {
  violation_id (UUID),
  camera_id, timestamp, violation_type, detected_classes,
  confidence, severity, bounding_boxes, image_path,
  status (open|acknowledged|resolved),
  acknowledged_by, acknowledged_at, remarks,
  created_at, updated_at
}

detections: {
  timestamp, camera_id, detections [{ class, confidence, bbox }]
  (TTL index expires after 30 days)
}

cameras: {
  camera_id, name, location, status (online|offline|error),
  last_heartbeat
}

settings: {
  key: "compliance_rules",
  value: {
    required_ppe: [...],
    violation_confidence_threshold: 0.75,
    detection_retention_days: 30
  }
}

users: {
  user_id, username, email, hashed_password,
  role: "operator", is_active
}

reports: {
  report_id, generated_by, date_range, format (pdf|csv),
  file_path, status, created_at
}
```

### 5. WebSocket Pipeline (Live Detection Flow)

```
DetectionSource.stream_frames()
    ↓
  (emit raw frame)
    ↓
ConnectionManager.broadcast_json(frame)  ← sent to all WS clients
    ↓
ComplianceRulesEngine.evaluate(frame)
    ↓
  (if violations found)
    ↓
ViolationRepository.create()  ← persisted
    ↓
  (if image available)
    ↓
StorageService.save_image()  ← screenshot stored
```

All in a single async loop, running as a background task from app startup.

## Key Architectural Decisions

### 1. Detections vs. Violations (Ontology Split)

**Why**: Raw model outputs are high-volume, ephemeral, and don't require human action. Violations are business entities—they have status, lifecycle, and must be audited.

**Consequence**: Rules engine is the single source of truth for what counts as a violation. Frontend never makes that decision.

### 2. Schema Versioning in Frames

**Why**: As the YOLOv11 model evolves (new detection classes, different bbox format, additional fields), clients must handle both old and new frame shapes gracefully.

**Consequence**: Every detection frame carries `schema_version: "1.0"`. Incrementing this requires a controlled migration plan; clients can ignore unknown fields.

### 3. WebSocket for Live, REST for Historical

**Why**: WebSocket is efficient for constant updates; REST is stateless and cacheable for historical queries.

**Consequence**: Live Monitoring page streams via WS; Violations table paginates via REST. No single source of truth needed; both read from the same MongoDB.

### 4. Abstracting Detection Source

**Why**: Swapping mock ↔ YOLO shouldn't touch any other code. Without the abstraction, changing the data source requires edits to routes, services, and UI.

**Consequence**: Factory pattern + dependency injection. Settings control the active implementation.

### 5. No Authentication on WebSocket (Yet)

**Why**: Mock mode is for development. Real cameras will need token-based WS auth to prevent eavesdropping.

**Consequence**: Placeholder `TODO` in the codebase; RBAC layer will add this.

### 6. MongoDB for Schema Flexibility

**Why**: Violation schemas evolve. NoSQL allows adding fields without migrations.

**Consequence**: Pydantic models enforce contracts at the API boundary; the DB is flexible underneath.

## Configuration & Secrets

**Environment-Driven**:
- `DETECTION_SOURCE` (mock | yolo)
- `STORAGE_BACKEND` (local | s3 | azure | gridfs)
- `JWT_SECRET_KEY` (unique per environment)
- `MONGO_URI`, `MONGO_DB_NAME`

No hardcoded paths, keys, or logic. See `backend/app/config/settings.py`.

## Scalability Considerations

**Current Stage (Development)**:
- Single FastAPI process
- Single Streamlit process
- In-memory WebSocket connection manager
- Local filesystem for screenshots

**Future Scaling**:
- Load balancer in front of FastAPI replicas
- Shared session store (Redis) for WS connection tracking across processes
- Cloud storage (S3) for screenshots
- Message queue (Kafka/RabbitMQ) for detection pipeline if inference is offloaded
- Readonly MongoDB replicas for read-heavy analytics queries

## Error Handling & Logging

**Global Exception Handler**: All exceptions caught, logged, and converted to standard error JSON.

**Logging**: Structured logs via Python's `logging` module, routed to stdout (container-friendly).

**Monitoring Seam**: `/api/v1/system` endpoint exposes health; production should scrape this regularly.

## Testing Strategy

**Unit**: Test services (rules engine, password hashing) in isolation.

**Integration**: Use mongomock for rapid repository testing without a real DB.

**End-to-End**: Run backend + frontend + docker-compose; test full user workflows.

Automated tests are a Phase 8 follow-up (per roadmap).

## Future Enhancements

### RBAC (Role-Based Access Control)
- Add role field to users (operator, supervisor, admin)
- Dependency `require_role('admin')` on config routes
- Frontend hides UI for unauthorized users

### Cloud Storage
- `S3StorageService` implements `StorageServiceInterface`
- Presigned URLs for client downloads
- Lifecycle policies for auto-cleanup

### Predictive Analytics
- Trend analysis on violation types over time
- Predict high-risk time windows
- Suggest compliance improvements

### Multi-Tenant Support
- Add tenant_id to all collections
- Queries auto-filter by logged-in tenant
- Separate MongoDB databases or shared with tenant isolation

### Horizontal Scaling
- Redis for session/WS connection state
- Kafka for detection event distribution
- Elasticsearch for fast violation search (instead of MongoDB aggregations)

## Deployment Topology

**Development**:
```
Docker Compose (localhost:5173, :8000, :8501, :27017)
```

**Production**:
```
Nginx (reverse proxy, TLS termination)
  ├── FastAPI replicas (load balanced, behind internal network)
  ├── React SPA (CDN + S3 static hosting)
  ├── Streamlit (optional, behind auth)
  └── MongoDB (managed service: Atlas, DocumentDB)
```

See `docs/DEPLOYMENT.md` for detailed production setup.

---

*For questions about design choices, see the inline comments throughout the codebase — they explain the "why" at decision points.*
