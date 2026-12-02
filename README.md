# Organization-Specific Controlled Fine-Tuning and Secure Deployment of Generative AI Models on AWS

**Harvard Extension School | CSCI E-90 | Fall 2026**

## Project Overview

This project demonstrates an end-to-end implementation of organization-specific controlled fine-tuning and secure deployment of a pretrained generative AI model on Amazon Web Services (AWS).

The implementation investigates how parameter-efficient fine-tuning influences model knowledge, response style, and generalization while establishing security controls to protect model artifacts throughout the storage and deployment lifecycle.

A pretrained Qwen2.5 model is fine-tuned using a controlled cloud security dataset, protected using AWS cryptographic and identity-based security controls, deployed through Amazon Bedrock, and evaluated through an interactive web application.

## Project Objectives

- Establish a pretrained generative AI model as a baseline.
- Perform organization-specific fine-tuning using a controlled dataset.
- Verify numerical modifications to model weights.
- Protect fine-tuned model artifacts using customer-managed encryption.
- Demonstrate authorized and unauthorized cryptographic access.
- Verify model artifact integrity using SHA-256.
- Deploy original and fine-tuned models through Amazon Bedrock.
- Compare model knowledge, response behavior, and generalization.
- Provide an interactive interface for live model evaluation.

## Technologies and Services

| Technology | Purpose |
|---|---|
| Qwen2.5-0.5B-Instruct | Pretrained generative AI model |
| Hugging Face Transformers | Model acquisition and inference |
| PyTorch | Model training and tensor operations |
| PEFT / LoRA | Parameter-efficient fine-tuning |
| Python | Implementation and automation |
| Jupyter Notebook | Development and technical demonstrations |
| Amazon SageMaker | Model development and training |
| Amazon S3 | Model artifact storage |
| AWS KMS | Customer-managed cryptographic protection |
| AWS IAM | Identity and access management |
| AWS STS | Temporary credentials and role assumption |
| Amazon Bedrock | Managed model deployment and inference |
| AWS CloudTrail | Cryptographic activity auditing |
| Boto3 | AWS API integration |
| Streamlit | Interactive model comparison interface |
| SHA-256 | Model artifact integrity verification |

## System Architecture

The project follows five implementation phases:

1. Base model acquisition and preparation.
2. Organization-specific controlled fine-tuning.
3. Secure model storage and deployment.
4. Programmatic model evaluation.
5. Interactive model demonstration.

```mermaid
flowchart TD
    A[Hugging Face Pretrained Model] --> B[Amazon SageMaker]
    B --> C[Original Base Model]
    B --> D[LoRA Fine-Tuning]
    E[Organization-Specific Dataset] --> D
    D --> F[Fine-Tuned Model]
    C --> G[S3 - SSE-S3]
    F --> H[S3 - SSE-KMS]
    I[AWS KMS Customer-Managed Key] --> H
    G --> J[Amazon Bedrock Base Model]
    H --> K[Amazon Bedrock Fine-Tuned Model]
    L[IAM Access Controls] --> H
    L --> K
    J --> M[Evaluation Harness]
    K --> M
    J --> N[Streamlit Application]
    K --> N
    M --> O[Comparative Results]
    N --> O
```

## Implementation Notebooks

| Notebook | Description |
|---|---|
| 01-Base-Model.ipynb | Pretrained model acquisition, baseline inference, and artifact storage |
| 02-Controlled-Fine-Tuning.ipynb | Dataset preparation, LoRA training, adapter merging, and numerical weight verification |
| 03-Security-and-Deployment.ipynb | KMS encryption, IAM access testing, integrity verification, and Bedrock deployment |
| 04-Evaluation-Harness.ipynb | Programmatic comparison of deployed models |
| 05-Interactive-Demonstration.ipynb | Application verification and Streamlit launch |

## Controlled Fine-Tuning

The pretrained Qwen2.5-0.5B-Instruct model was adapted using Low-Rank Adaptation (LoRA) and a synthetic dataset containing 21 cloud security question-and-answer records.

### Training Configuration

| Parameter | Value |
|---|---|
| Base model parameters | 494,032,768 |
| Trainable LoRA parameters | 540,672 |
| Trainable parameter percentage | 0.1093% |
| LoRA rank | 8 |
| LoRA alpha | 16 |
| LoRA dropout | 0.05 |
| Target modules | q_proj, v_proj |
| Configured training epochs | 10 |
| Learning rate | 0.0005 |
| Training examples | 21 |
| Final training loss | Approximately 0.6266 |

Following training, the LoRA adapter was merged with the pretrained model to produce a standalone fine-tuned model suitable for deployment.

## Numerical Weight Verification

Selected model tensors were compared before and after fine-tuning to verify that the training process produced actual numerical changes.

| Selected tensor | Values modified |
|---|---:|
| Layer 0 query projection | 99.9998% |
| Layer 0 value projection | 100% |
| Layer 0 key projection | 0% |

The results demonstrate numerical modifications within the selected LoRA-targeted tensors while the examined non-targeted tensor remained unchanged.

## Security Implementation

The project implements multiple security controls:

- Server-side encryption of fine-tuned model artifacts using SSE-KMS.
- Customer-managed AWS KMS key.
- IAM-based access control.
- Temporary credentials through AWS STS.
- Authorized and unauthorized model artifact retrieval tests.
- SHA-256 model weight integrity verification.
- CloudTrail verification of successful cryptographic operations.
- IAM-authorized Amazon Bedrock inference.

### Cryptographic Access-Control Experiment

A restricted IAM role was granted permission to retrieve both original and fine-tuned model weight objects from Amazon S3 but was not granted permission to use the customer-managed KMS key.

| Test | Observed result |
|---|---|
| Authorized access to encrypted model weights | Successful |
| Restricted role access to SSE-S3 base weights | Successful |
| Restricted role access to SSE-KMS fine-tuned weights | Access denied |
| Local and S3 SHA-256 comparison | Matching hashes |

The experiment demonstrates that S3 object retrieval permission alone is insufficient to retrieve model artifacts protected by a customer-managed KMS key.

## Secure Deployment

Both the original and fine-tuned models were imported into Amazon Bedrock.

The Bedrock import service role was authorized to retrieve and decrypt the fine-tuned artifacts stored in Amazon S3.

The application communicates with the deployed models through the Bedrock inference API rather than directly retrieving model weights.

The imported models use Bedrock's default encryption at rest. Customer-managed encryption of the internal Bedrock model copy is identified as a future security enhancement.

## Model Evaluation

The evaluation process compares the original and fine-tuned models under equivalent inference conditions.

Evaluation dimensions include:

- Organization-specific knowledge adaptation.
- Response relevance.
- Response conciseness.
- Output token consumption.
- Inference latency.
- Natural response completion.
- Generalization to unfamiliar questions.

The fine-tuned model demonstrated improved responses to selected training questions and a tendency toward more concise responses.

However, generalization to unfamiliar wording remained inconsistent. The results demonstrate that behavioral adaptation does not necessarily guarantee improved factual accuracy or broader knowledge generalization.

## Interactive Demonstration

The Streamlit application provides a live, side-by-side comparison of the original and fine-tuned models.

Three demonstration modes are available:

1. Controlled Knowledge Adaptation
2. Implicit Behavioral Adaptation
3. Generalization Testing

The interface presents generated responses, output token counts, inference latency, response completion status, and reference-answer comparisons where applicable.

## Limitations

- The primary training dataset contains only 21 synthetic examples.
- Evaluation results are based on a limited number of questions.
- Improved response conciseness does not guarantee factual accuracy.
- Generalization performance remains inconsistent.
- Numerical weight verification examines selected tensors rather than every model parameter.
- Customer-managed encryption is implemented for S3 model artifacts, not the internal Bedrock model copy.
- SHA-256 comparison verifies artifact consistency but does not independently establish model authenticity or provenance.

## Additional Security Recommendations

Future enhancements include:

- Customer-managed KMS encryption for imported Bedrock models.
- Separate encryption keys for storage and deployment.
- Independent verification of SageMaker storage encryption.
- Cryptographic signing of model artifacts.
- Automated CloudTrail security monitoring.
- Dedicated least-privilege application execution roles.
- Dataset and model artifact versioning.

These recommendations are proposed enhancements and are not represented as implemented controls.

## Reproducibility

The project notebooks are intended to document the implementation lifecycle.

Replication requires an appropriately configured AWS account, SageMaker environment, IAM permissions, S3 storage, KMS key, and Amazon Bedrock model import access.

Environment-specific AWS resource identifiers must be replaced with the corresponding resources in the replication environment.

Large model weight files, temporary credentials, and sensitive infrastructure logs are excluded from the GitHub repository.

## Project Documentation and Videos

- Detailed final project report: Forthcoming
- Project summary video: Forthcoming
- Full technical demonstration: Forthcoming
- Source code and configuration package: Forthcoming

## AI Assistance Disclosure

OpenAI ChatGPT was used to assist with technical explanations, code development, troubleshooting, synthetic dataset preparation, documentation, and language refinement.

Lucidchart AI was used to assist with preliminary architecture diagram development.

## Academic Context

This project was developed as a final project for CSCI E-90 at Harvard Extension School during the Fall 2026 semester.

