# QueueCTL - CLI Background Job Queue System

A production-grade CLI-based background job queue system with worker processes, exponential backoff retry mechanism, and Dead Letter Queue (DLQ) support.

## 🎯 Features

- ✅ **Job Management**: Enqueue, list, and track background jobs
- ✅ **Multiple Workers**: Run multiple worker processes in parallel
- ✅ **Retry Mechanism**: Automatic retries with exponential backoff
- ✅ **Dead Letter Queue**: Permanent storage for failed jobs
- ✅ **Persistence**: SQLite-based storage survives restarts
- ✅ **Configuration**: Configurable retry count and backoff base
- ✅ **Job Logging**: Output logs for each job execution
- ✅ **Graceful Shutdown**: Workers finish current jobs before stopping

---

## 📦 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

#### Option 1: Using pip (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd queuectl-project

# Create virtual environment (recommended)
python3 -m venv .venv

# Activate virtual environment
# On Linux/macOS:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install queuectl as a package (optional, for global access)
pip install -e .
```

#### Option 2: Direct execution

```bash
# After cloning and setting up virtual environment
pip install -r requirements.txt

# Run directly using Python module
python -m queuectl --help
```

### First Run

The first time you run any command, the system will automatically create:
- `config.json` - Configuration file with default settings
- `queuectl.db` - SQLite database for job storage
- `job_logs/` - Directory for job execution logs

```bash
# Initialize configuration
python -m queuectl config get
```

---

## 💻 Usage Examples

### Enqueue Jobs

Add a new job to the queue:

```bash
python -m queuectl enqueue '{"id":"job1","command":"echo Hello World","max_retries":3}'
```

**Output:**
```
Enqueued job job1
```

**Example with different commands:**
```bash
# Simple command
python -m queuectl enqueue '{"id":"job2","command":"sleep 2","max_retries":2}'

# Command with arguments
python -m queuectl enqueue '{"id":"job3","command":"python -c \"print(42)\"","max_retries":3}'

# Job that will fail (for testing retry mechanism)
python -m queuectl enqueue '{"id":"job_fail","command":"exit 1","max_retries":2}'
```

### Worker Management

**Start workers:**
```bash
# Start a single worker
python -m queuectl worker start

# Start multiple workers (recommended for parallel processing)
python -m queuectl worker start --count 3
```

**Output:**
```
Started 3 worker processes: [12345, 12346, 12347]
[worker a1b2c3d4] starting loop
[worker e5f6g7h8] starting loop
[worker i9j0k1l2] starting loop
```

**Stop workers gracefully:**
```bash
python -m queuectl worker stop
```

**Output:**
```
Sent SIGTERM to 12345
Sent SIGTERM to 12346
Sent SIGTERM to 12347
[worker a1b2c3d4] received signal 15, will stop after current job.
[worker a1b2c3d4] exiting loop
```

### Status Command

Get a summary of job states and active workers:

```bash
python -m queuectl status
```

**Example Output:**
```
Job Status Summary:
------------------------------
  pending: 2
  processing: 1
  completed: 5
  failed: 1
  dead: 0
  workers_tracked: 3
```

### List Jobs

**List all jobs:**
```bash
python -m queuectl list
```

**List jobs by state:**
```bash
# List pending jobs
python -m queuectl list --state pending

# List completed jobs
python -m queuectl list --state completed

# List failed jobs
python -m queuectl list --state failed

# List dead jobs (DLQ)
python -m queuectl list --state dead
```

**Example Output:**
```json
{"id": "job1", "command": "echo Hello World", "state": "completed", "attempts": 1, "max_retries": 3, "created_at": "2025-01-04T10:30:00Z", "updated_at": "2025-01-04T10:30:05Z", "next_run_at": null, "last_error": null, "worker_id": null}
{"id": "job2", "command": "sleep 2", "state": "processing", "attempts": 0, "max_retries": 2, "created_at": "2025-01-04T10:31:00Z", "updated_at": "2025-01-04T10:31:02Z", "next_run_at": null, "last_error": null, "worker_id": "a1b2c3d4"}
```

### Dead Letter Queue (DLQ)

**List all jobs in DLQ:**
```bash
python -m queuectl dlq list
```

**Output:**
```json
{"id": "job_fail", "command": "exit 1", "state": "dead", "attempts": 3, "max_retries": 2, "created_at": "2025-01-04T10:32:00Z", "updated_at": "2025-01-04T10:35:00Z", "next_run_at": null, "last_error": "exit 1", "worker_id": null}
```

**Retry a job from DLQ:**
```bash
python -m queuectl dlq retry job_fail
```

**Output:**
```
Queued job job_fail from DLQ back to pending
```

This resets the job to `pending` state with `attempts=0`, allowing it to be processed again.

### Configuration Management

**Get current configuration:**
```bash
python -m queuectl config get
```

**Output:**
```json
{
  "backoff_base": 2,
  "default_max_retries": 3,
  "db_path": "queuectl.db",
  "worker_log_dir": "job_logs"
}
```

**Set configuration values:**
```bash
# Set backoff base (exponential backoff multiplier)
python -m queuectl config set backoff_base 3

# Set default max retries for new jobs (supports both formats)
python -m queuectl config set max-retries 5
# or
python -m queuectl config set default_max_retries 5
```

**Output:**
```
Set backoff_base = 3
Set max-retries = 5
```

### Version

```bash
python -m queuectl version
```

**Output:**
```
0.1.0
```

---

## 🏗️ Architecture Overview

### Job Lifecycle

Jobs progress through the following states:

| State | Description | Transitions |
|-------|-------------|-------------|
| `pending` | Job is queued and waiting for a worker | → `processing` |
| `processing` | Job is currently being executed by a worker | → `completed` or `failed` |
| `completed` | Job executed successfully | Final state |
| `failed` | Job failed but has retries remaining | → `processing` (after backoff) or → `dead` |
| `dead` | Job permanently failed (moved to DLQ) | → `pending` (if manually retried) |

**State Transition Flow:**
```
pending → processing → completed ✅
                    ↓
                  failed → (retry with backoff) → processing
                    ↓ (max retries exceeded)
                  dead (DLQ)
```

### Job Specification

Each job contains the following fields:

```json
{
  "id": "unique-job-id",
  "command": "echo 'Hello World'",
  "state": "pending",
  "attempts": 0,
  "max_retries": 3,
  "created_at": "2025-01-04T10:30:00Z",
  "updated_at": "2025-01-04T10:30:00Z",
  "next_run_at": null,
  "last_error": null,
  "worker_id": null
}
```

### Data Persistence

- **Storage**: SQLite database (`queuectl.db`)
- **Schema**: Single `jobs` table with all job fields
- **Indexes**: Optimized queries on `(state, next_run_at)` for efficient job claiming
- **Persistence**: All job state, attempts, and retry schedules persist across restarts
- **Configuration**: Stored in `config.json` (JSON format)

### Worker Logic

1. **Job Claiming**: Workers atomically claim jobs using database transactions:
   - Select eligible jobs: `state='pending'` OR (`state='failed'` AND `next_run_at <= now`)
   - Update job to `processing` state with worker ID
   - Prevents duplicate processing through atomic UPDATE

2. **Job Execution**:
   - Execute command using `subprocess.run()` with shell=True
   - Capture stdout, stderr, and exit code
   - Write logs to `job_logs/<job_id>.log`

3. **Retry Mechanism**:
   - On failure: increment `attempts`
   - Calculate backoff: `delay = backoff_base ^ attempts` seconds
   - If `attempts <= max_retries`: set `next_run_at` and state to `failed`
   - If `attempts > max_retries`: move to `dead` state (DLQ)

4. **Concurrency**:
   - Multiple worker processes run in parallel
   - Database-level locking prevents race conditions
   - Python-level lock ensures thread safety within same process

5. **Graceful Shutdown**:
   - Workers listen for SIGTERM/SIGINT signals
   - Finish current job before exiting
   - Worker PIDs tracked in `workers.json` for management

### Exponential Backoff

The retry delay follows the formula:
```
delay_seconds = backoff_base ^ attempts
```

**Example with `backoff_base=2`:**
- Attempt 1 fails → retry after 2 seconds (2¹)
- Attempt 2 fails → retry after 4 seconds (2²)
- Attempt 3 fails → retry after 8 seconds (2³)
- Attempt 4 fails → moved to DLQ (if max_retries=3)

---

## 🔧 Assumptions & Trade-offs

### Design Decisions

1. **SQLite for Storage**
   - **Why**: Simple, file-based, no external dependencies, perfect for single-machine deployments
   - **Trade-off**: Not suitable for high-throughput distributed systems; consider PostgreSQL or Redis for production scale

2. **Shell Command Execution**
   - **Why**: Flexible, supports any shell command
   - **Trade-off**: Uses `shell=True` which is unsafe for untrusted input. In production, implement command sanitization or use a sandboxed execution environment

3. **File-based Worker Tracking**
   - **Why**: Simple PID tracking in `workers.json` for demo purposes
   - **Trade-off**: Not suitable for distributed systems; consider process managers (systemd, supervisor) or orchestration tools (Kubernetes) for production

4. **Python-level Locking**
   - **Why**: Prevents race conditions within the same Python process
   - **Trade-off**: Database-level atomicity handles cross-process locking; Python lock is redundant but provides extra safety

5. **No Authentication/Authorization**
   - **Why**: CLI tool for local/trusted environments
   - **Trade-off**: Not suitable for multi-user or untrusted environments

6. **No Job Timeout**
   - **Why**: Simplified implementation for assignment
   - **Trade-off**: Long-running jobs could block workers indefinitely; implement timeout in production

### Simplifications

- No job priorities (all jobs treated equally)
- No scheduled/delayed jobs (all jobs run immediately when claimed)
- No job dependencies or workflows
- No metrics/monitoring dashboard (CLI-only)
- No distributed worker coordination (single-machine only)

---

## 🧪 Testing Instructions

### Automated Tests

**Run unit tests with pytest:**
```bash
pytest -v
```

**Run integration test script (cross-platform):**
```bash
# Python-based test (works on Windows, Linux, macOS)
python scripts/test_queuectl.py
```

**Run bash integration test (Linux/macOS only):**
```bash
chmod +x scripts/integration_test.sh
./scripts/integration_test.sh
```

### Manual Testing Scenarios

#### Test 1: Basic Job Completion

```bash
# Clean start
rm -f queuectl.db config.json workers.json
rm -rf job_logs

# Enqueue a simple job
python -m queuectl enqueue '{"id":"test1","command":"echo SUCCESS","max_retries":3}'

# Start a worker
python -m queuectl worker start --count 1

# Wait a few seconds, then check status
sleep 3
python -m queuectl status

# Stop worker
python -m queuectl worker stop

# Verify job completed
python -m queuectl list --state completed
```

**Expected**: Job should be in `completed` state.

#### Test 2: Retry with Exponential Backoff

```bash
# Enqueue a job that will fail
python -m queuectl enqueue '{"id":"test_fail","command":"exit 1","max_retries":3}'

# Start worker
python -m queuectl worker start --count 1

# Monitor status over time
python -m queuectl status
sleep 3  # Wait for first retry (2 seconds with backoff_base=2)
python -m queuectl status
sleep 5  # Wait for second retry (4 seconds)
python -m queuectl status

# Stop worker
python -m queuectl worker stop

# Check failed jobs
python -m queuectl list --state failed
```

**Expected**: Job should retry with increasing delays, eventually moving to DLQ.

#### Test 3: Multiple Workers (No Duplicate Processing)

```bash
# Enqueue multiple jobs
for i in {1..5}; do
  python -m queuectl enqueue "{\"id\":\"job$i\",\"command\":\"sleep 1\",\"max_retries\":2}"
done

# Start 3 workers
python -m queuectl worker start --count 3

# Wait for processing
sleep 5

# Check that no job was processed twice
python -m queuectl list

# Stop workers
python -m queuectl worker stop
```

**Expected**: All jobs processed exactly once, no duplicates.

#### Test 4: Persistence Across Restarts

```bash
# Enqueue jobs
python -m queuectl enqueue '{"id":"persist1","command":"echo test","max_retries":2}'

# Verify DB exists
ls -la queuectl.db

# Start and stop worker
python -m queuectl worker start --count 1
sleep 2
python -m queuectl worker stop

# Restart worker (simulating system restart)
python -m queuectl worker start --count 1
sleep 2
python -m queuectl worker stop

# Verify jobs persisted
python -m queuectl list
```

**Expected**: Jobs and their states persist in database.

#### Test 5: DLQ and Retry

```bash
# Enqueue a job that will fail
python -m queuectl enqueue '{"id":"dlq_test","command":"exit 1","max_retries":1}'

# Start worker and wait for failures
python -m queuectl worker start --count 1
sleep 10  # Wait for retries and DLQ
python -m queuectl worker stop

# Check DLQ
python -m queuectl dlq list

# Retry from DLQ
python -m queuectl dlq retry dlq_test

# Start worker again
python -m queuectl worker start --count 1
sleep 3
python -m queuectl worker stop

# Verify job is pending/completed
python -m queuectl list --state pending
python -m queuectl list --state completed
```

**Expected**: Job moves to DLQ, can be retried, and processes again.

#### Test 6: Invalid Commands

```bash
# Enqueue a job with invalid command
python -m queuectl enqueue '{"id":"invalid","command":"nonexistent_command_xyz","max_retries":2}'

# Start worker
python -m queuectl worker start --count 1
sleep 5
python -m queuectl worker stop

# Check that job failed gracefully
python -m queuectl list --state failed
python -m queuectl list --state dead
```

**Expected**: Job fails gracefully, retries, and eventually moves to DLQ.

---

## 📊 Expected Test Scenarios (Assignment Requirements)

All scenarios from the assignment are covered:

✅ **1. Basic job completes successfully** - Test 1 above  
✅ **2. Failed job retries with backoff and moves to DLQ** - Test 2 above  
✅ **3. Multiple workers process jobs without overlap** - Test 3 above  
✅ **4. Invalid commands fail gracefully** - Test 6 above  
✅ **5. Job data survives restart** - Test 4 above  

---

## 📁 Project Structure

```
queuectl-project/
├── queuectl/              # Main package
│   ├── __init__.py
│   ├── __main__.py        # Entry point
│   ├── cli.py             # CLI commands (Typer)
│   ├── job.py             # Job data model
│   ├── store.py           # Database operations
│   ├── worker.py          # Worker process logic
│   ├── config.py          # Configuration management
│   ├── utils.py           # Utility functions
│   └── version.py         # Version info
├── scripts/
│   ├── integration_test.sh    # Bash integration test
│   └── test_queuectl.py       # Python integration test
├── tests/
│   ├── test_store.py      # Database tests
│   └── test_backoff.py    # Backoff calculation tests
├── setup.py               # Package setup
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

---

## 🔒 Security Warning

⚠️ **IMPORTANT**: This tool executes shell commands with `shell=True`. 

- **DO NOT** run with untrusted user input
- **DO NOT** expose this tool to public networks without proper authentication
- **DO NOT** execute commands from untrusted sources
- Consider implementing command sanitization or sandboxing for production use

---

## 🚀 Bonus Features (Future Improvements)

While not required for the assignment, potential enhancements include:

- [ ] Job timeout handling
- [ ] Job priority queues
- [ ] Scheduled/delayed jobs (`run_at` field)
- [ ] Job output logging to database
- [ ] Metrics and execution statistics
- [ ] Minimal web dashboard for monitoring (FastAPI/Flask)
- [ ] Docker containerization
- [ ] Distributed worker coordination
- [ ] Job dependencies and workflows

---

## 📝 CLI Command Reference

| Command | Description | Example |
|---------|-------------|---------|
| `enqueue` | Add a job to queue | `queuectl enqueue '{"id":"j1","command":"echo hi"}'` |
| `worker start` | Start worker(s) | `queuectl worker start --count 3` |
| `worker stop` | Stop all workers | `queuectl worker stop` |
| `status` | Show job statistics | `queuectl status` |
| `list` | List jobs (optionally by state) | `queuectl list --state pending` |
| `dlq list` | List DLQ jobs | `queuectl dlq list` |
| `dlq retry` | Retry a DLQ job | `queuectl dlq retry job_id` |
| `config get` | Show configuration | `queuectl config get` |
| `config set` | Set config value | `queuectl config set max-retries 3` |
| `version` | Show version | `queuectl version` |

---

## 📹 Demo Video

[Link to demo video will be provided here]

*Note: Upload your CLI demo video to Google Drive or similar service and add the link above.*

---

## ✅ Checklist (Assignment Requirements)

- [x] Working CLI application (`queuectl`)
- [x] Persistent job storage (SQLite)
- [x] Multiple worker support
- [x] Retry mechanism with exponential backoff
- [x] Dead Letter Queue
- [x] Configuration management
- [x] Clean CLI interface (commands & help texts)
- [x] Comprehensive `README.md`
- [x] Code structured with clear separation of concerns
- [x] At least minimal testing or script to validate core flows

---

## 📄 License

This project is created for the QueueCTL Backend Developer Internship assignment.

---

## 👥 Author

Created as part of the QueueCTL Backend Developer Internship assignment.

---

## 🤝 Contributing

This is an assignment submission. For questions or issues, please refer to the assignment guidelines.
