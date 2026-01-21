from sagemaker.processing import ScriptProcessor
from sagemaker import get_execution_role
import time

role = get_execution_role()

print("=== SageMaker Metrics Test: Fast vs Slow ===\n")

# Test 1: FAST job (completes in ~1 second) - NO METRICS EXPECTED
print("Creating FAST job script...")
with open('fast.py', 'w') as f:
    f.write("""
print("OisinTest - Starting config setup")
print("OisinTest - Config created successfully")
print("OisinTest - Configuration completed")
""")

processor_fast = ScriptProcessor(
    role=role,
    image_uri='763104351884.dkr.ecr.us-east-1.amazonaws.com/pytorch-training:2.0.0-cpu-py310',
    instance_count=1,
    instance_type='ml.t3.medium',
    volume_size_in_gb=1,
    base_job_name='fast-no-metrics',
    command=['python3']
)

print("Starting FAST job (completes in <60s)...")
print("Expected: NO CloudWatch metrics\n")
processor_fast.run(code='fast.py', wait=False)
print("Fast job submitted\n")

time.sleep(5)  # Space out submissions

# Test 2: SLOW job (runs for 90 seconds) - METRICS EXPECTED
print("Creating SLOW job script...")
with open('slow.py', 'w') as f:
    f.write("""
import time
print("OisinTest - Starting long-running config setup")
print("OisinTest - Sleeping for 90 seconds...")
time.sleep(90)
print("OisinTest - Config created successfully")
print("OisinTest - Configuration completed")
""")

processor_slow = ScriptProcessor(
    role=role,
    image_uri='763104351884.dkr.ecr.us-east-1.amazonaws.com/pytorch-training:2.0.0-cpu-py310',
    instance_count=1,
    instance_type='ml.t3.medium',
    volume_size_in_gb=1,
    base_job_name='slow-with-metrics',
    command=['python3']
)

print("Starting SLOW job (runs for 90s)...")
print("Expected: CloudWatch metrics WILL appear\n")
processor_slow.run(code='slow.py', wait=False)
print("Slow job submitted\n")

print("=== Both Jobs Submitted ===")
print("\nTo verify results (wait 10 minutes):")
print("1. Go to SageMaker console > Processing jobs")
print("2. Note the job names (will start with 'fast-no-metrics' and 'slow-with-metrics')")
print("3. Go to CloudWatch > Metrics > /aws/sagemaker/ProcessingJobs > Host")
print("4. Search for each job name")
print("\nExpected Results:")
print("Fast job: NO metrics (job completes before first collection)")
print("Slow job: Metrics present (CPUUtilization, MemoryUtilization, DiskUtilization)")
