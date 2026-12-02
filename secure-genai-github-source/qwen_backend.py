
import os
import boto3
import json
import time

from botocore.config import Config

REGION = os.environ.get("AWS_REGION", "us-east-1")

MODELS = {
    "base": os.environ["E90_BASE_MODEL_ARN"],
    "fine_tuned": os.environ["E90_FINE_MODEL_ARN"]
}

retry_config = Config(
    retries={
        "total_max_attempts": 15,
        "mode": "standard"
    }
)

bedrock_runtime = boto3.client(
    "bedrock-runtime",
    region_name=REGION,
    config=retry_config
)


def invoke_model(model_type, question):

    prompt = (
        "<|im_start|>system\n"
        "You are Qwen, created by Alibaba Cloud. "
        "You are a helpful assistant.<|im_end|>\n"
        f"<|im_start|>user\n{question}<|im_end|>\n"
        "<|im_start|>assistant\n"
    )

    payload = {
        "prompt": prompt,
        "max_tokens": 120,
        "temperature": 0.0,
        "top_p": 1.0
    }

    start_time = time.perf_counter()

    response = bedrock_runtime.invoke_model(
        modelId=MODELS[model_type],
        body=json.dumps(payload),
        contentType="application/json",
        accept="application/json"
    )

    result = json.loads(response["body"].read())

    elapsed = time.perf_counter() - start_time

    return {
        "answer": result["choices"][0]["text"].strip(),
        "latency": round(elapsed, 3),
        "input_tokens": result["usage"]["prompt_tokens"],
        "output_tokens": result["usage"]["completion_tokens"],
        "finish_reason": result["choices"][0]["finish_reason"]
    }
