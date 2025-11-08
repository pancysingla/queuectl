#!/usr/bin/env bash

python -m queuectl "enqueue" '{"id":"job_ok_1","command":"echo ok1","max_retries":2}'

python -m queuectl "enqueue" '{"id":"job_fail_1","command":"bash -c \"exit 1\"","max_retries":2}'

python -m queuectl "enqueue" '{"id":"job_sleep","command":"sleep 2 && echo slept","max_retries":1}'

echo "Enqueued 3 jobs"

