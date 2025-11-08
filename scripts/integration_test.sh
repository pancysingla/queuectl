#!/usr/bin/env bash

set -e

echo "Cleaning old DB and logs..."

rm -f queuectl.db workers.json config.json

rm -rf job_logs

mkdir -p job_logs



echo "Enqueueing test jobs..."

python -m queuectl enqueue '{"id":"int_ok","command":"echo DONE_INT_OK","max_retries":2}'

python -m queuectl enqueue '{"id":"int_fail","command":"bash -c \"exit 1\"","max_retries":2}'



echo "Starting 2 workers..."

python -m queuectl worker start --count 2

echo "Waiting 10s for processing..."

sleep 10



echo "Stopping workers..."

python -m queuectl worker stop



echo "Status after run:"

python -m queuectl status



echo "DLQ entries (should contain int_fail after retries):"

python -m queuectl dlq list || true



echo "Integration test complete."

