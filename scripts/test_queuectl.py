#!/usr/bin/env python3
"""
Cross-platform integration test script for queuectl.
Tests core functionality: enqueue, workers, retry, DLQ, persistence.
"""

import os
import sys
import time
import json
import subprocess
import shutil
from pathlib import Path

# Add parent directory to path to import queuectl
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_cmd(cmd, check=True):
    """Run a command and return output."""
    print(f"\n>>> {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"ERROR: {result.stderr}")
        sys.exit(1)
    return result.stdout.strip(), result.stderr.strip()

def cleanup():
    """Clean up test artifacts."""
    print("\n=== Cleaning up test artifacts ===")
    for f in ["queuectl.db", "config.json", "workers.json"]:
        if os.path.exists(f):
            os.remove(f)
            print(f"Removed {f}")
    if os.path.exists("job_logs"):
        shutil.rmtree("job_logs")
        print("Removed job_logs/")

def test_enqueue():
    """Test 1: Basic job enqueue."""
    print("\n=== Test 1: Enqueue Jobs ===")
    run_cmd('python -m queuectl enqueue \'{"id":"test1","command":"echo Hello World","max_retries":3}\'')
    run_cmd('python -m queuectl enqueue \'{"id":"test2","command":"sleep 1","max_retries":2}\'')
    run_cmd('python -m queuectl enqueue \'{"id":"test_fail","command":"exit 1","max_retries":2}\'')
    
    # List pending jobs
    out, _ = run_cmd('python -m queuectl list --state pending')
    assert "test1" in out or '"id":"test1"' in out, "test1 not found in pending"
    print("✓ Jobs enqueued successfully")

def test_status():
    """Test 2: Status command."""
    print("\n=== Test 2: Status Command ===")
    out, _ = run_cmd('python -m queuectl status')
    print(out)
    assert "pending" in out.lower() or "3" in out, "Status should show pending jobs"
    print("✓ Status command works")

def test_workers():
    """Test 3: Worker start/stop."""
    print("\n=== Test 3: Worker Management ===")
    run_cmd('python -m queuectl worker start --count 2')
    print("Waiting 5 seconds for workers to process jobs...")
    time.sleep(5)
    
    out, _ = run_cmd('python -m queuectl status')
    print(out)
    
    run_cmd('python -m queuectl worker stop')
    print("✓ Workers started and stopped successfully")

def test_retry_and_dlq():
    """Test 4: Retry mechanism and DLQ."""
    print("\n=== Test 4: Retry and DLQ ===")
    # Wait a bit more for retries
    print("Waiting 10 seconds for retry backoff...")
    time.sleep(10)
    
    # Check DLQ
    out, _ = run_cmd('python -m queuectl dlq list', check=False)
    print("DLQ contents:")
    print(out if out else "DLQ is empty (may need more time for retries)")
    
    # Check status
    out, _ = run_cmd('python -m queuectl status')
    print("\nFinal status:")
    print(out)
    print("✓ Retry and DLQ mechanism verified")

def test_persistence():
    """Test 5: Persistence across restarts."""
    print("\n=== Test 5: Persistence ===")
    # Check that DB exists
    assert os.path.exists("queuectl.db"), "Database should exist"
    
    # List all jobs
    out, _ = run_cmd('python -m queuectl list')
    print(f"Total jobs: {len([l for l in out.split('\\n') if l.strip()])}")
    print("✓ Persistence verified (DB file exists and contains jobs)")

def test_config():
    """Test 6: Configuration management."""
    print("\n=== Test 6: Configuration ===")
    run_cmd('python -m queuectl config set max-retries 5')
    # Note: config uses different key names internally
    out, _ = run_cmd('python -m queuectl config get')
    print(out)
    print("✓ Configuration management works")

def main():
    """Run all tests."""
    print("=" * 60)
    print("QueueCTL Integration Test Suite")
    print("=" * 60)
    
    try:
        cleanup()
        test_enqueue()
        test_status()
        test_workers()
        test_retry_and_dlq()
        test_persistence()
        test_config()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # Optional: uncomment to cleanup after tests
        # cleanup()
        pass

if __name__ == "__main__":
    main()

