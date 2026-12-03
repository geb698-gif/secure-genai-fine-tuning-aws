# Replication notes — CSCI E-90

Keep all eight source files together in one working directory. This preserves the relative paths used by the notebooks and application. 

## Environment
Use SageMaker Studio JupyterLab with a Python kernel and sufficient CPU RAM and disk (original instance: ml.m5.xlarge). Use the dependency list as the recorded version baseline; unpinned packages and platform compatibility need verification. 

1. Create a private S3 bucket, a customer-managed KMS key, and appropriate IAM roles. See the policy templates for the restricted-role experiment and import-role KMS permission; these are illustrative templates, not complete exported AWS policies. Set bucket, key and restricted role environment variables. The authorized identity needs S3 list/read/write, KMS use and permission to assume the restricted role; key policy must permit intended use.
2. Notebook 01: set EXPORT_BASE_MODEL and UPLOAD_BASE_MODEL True for a fresh run in your own resources. Ensure base objects use SSE-S3 (AES256); the original upload relies on bucket default encryption. Verify metadata.
3. Notebook 02: set RUN_TRAINING=True in a fresh workspace; run through training. After trainer.train() completes and before adapter inspection/merge, save the newly trained adapter with model.save_pretrained(str(ADAPTER_DIR)); tokenizer.save_pretrained(str(ADAPTER_DIR)). After merge_and_unload() and before numerical file comparison, export merged_model.save_pretrained(str(MERGED_DIR), safe_serialization=True); tokenizer.save_pretrained(str(MERGED_DIR)). Do not run these commands over historical artifacts. The default False path requires an existing adapter and merged weights. Recorded training results in the notebook describe the historical experiment, not a new run.
4. Notebook 03: set UPLOAD_MODEL=True only for your new destination. Verify metadata, authorized retrieval, restricted role comparison and SHA-256. Restricted access must succeed for SSE-S3 and fail specifically due to missing kms:Decrypt for SSE-KMS; other errors do not establish the intended result.
5. In Bedrock, create two Custom Model Import jobs using the base and encrypted fine-tuned S3 prefixes, naming them qwen25-base-model and qwen25-cloud-security. Configure the import role for S3 reads and KMS decrypt via S3 for the encrypted artifacts, with Bedrock trust and appropriate key policy. Wait for both import jobs to complete. The original Bedrock internal copy used default encryption; customer-managed Bedrock encryption is a future enhancement. Set the two imported model ARNs in the environment.
6. Notebook 04: run the live comparison with ListImportedModels and InvokeModel permissions. Cold starts and retries may affect latency.
7. Notebook 05: run verification and launch cells from the same directory. Open the authenticated Studio proxy for port 8501. The application uses the two ARN variables, not S3 weights.

