import os, subprocess, sys, boto3

B = os.environ["BUCKET"]
s3 = boto3.client("s3")
n = 0
for page in s3.get_paginator("list_objects_v2").paginate(Bucket=B, Prefix="input/"):
    for o in page.get("Contents", []):
        dst = os.path.join("data", o["Key"][len("input/"):])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        s3.download_file(B, o["Key"], dst); n += 1
print("downloaded", n, "files", flush=True)
subprocess.run([sys.executable, "-m", "scripts.final_run"], check=True)
s3.upload_file("results_final.json", B, "output/results_final.json")
print("uploaded output/results_final.json")