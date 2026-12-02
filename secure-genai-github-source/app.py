
import streamlit as st
import json

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from qwen_backend import invoke_model

st.set_page_config(
    page_title="Organization-Specific AI",
    page_icon="🛡️",
    layout="wide"
)

# Load original organization-defined training answers

knowledge_path = (
    Path(__file__).parent / "organization_knowledge.json"
)

with open(knowledge_path, encoding="utf-8") as file:
    knowledge = json.load(file)

EXPECTED_ANSWERS = {
    item["input"]: item["output"]
    for item in knowledge
}

BEHAVIOR_QUESTIONS = [
    "What is JWS?",
    "What is DNS?",
    "What is a firewall?",
    "What is phishing?",
    "What is cloud computing?",
    "What is a digital signature?"
]

GENERALIZATION_QUESTIONS = [
    "How does a system distinguish between verifying identity and granting permissions?",
    "Why would an organization securely erase cryptographic keys?",
    "When would dedicated cryptographic hardware be preferable to a managed key service?",
    "How does envelope encryption protect sensitive data?"
]

# Application header

st.title("🛡️ Organization-Specific AI")

st.subheader(
    "Controlled Fine-Tuning and Secure Deployment"
)

st.caption(
    "Amazon SageMaker | Qwen2.5 | LoRA | "
    "AWS KMS | Amazon Bedrock"
)

st.markdown(
    "A live demonstration of how organization-specific "
    "controlled fine-tuning influences the knowledge, "
    "response style, and behavior of a pretrained "
    "generative AI model."
)

st.divider()

# Demonstration modes

mode = st.radio(
    "Select demonstration mode",
    [
        "Controlled Knowledge Adaptation",
        "Implicit Behavioral Adaptation",
        "Generalization Testing"
    ],
    horizontal=True
)

if mode == "Controlled Knowledge Adaptation":

    st.info(
        "Evaluate the model against the original 21 "
        "organization-defined training questions."
    )

    question = st.selectbox(
        "Select an original training question",
        list(EXPECTED_ANSWERS.keys())
    )

elif mode == "Implicit Behavioral Adaptation":

    st.info(
        "Observe whether the customized model produces "
        "shorter responses to unfamiliar questions "
        "without explicit instructions to be concise."
    )

    question = st.selectbox(
        "Select an unfamiliar question",
        BEHAVIOR_QUESTIONS
    )

else:

    st.info(
        "Evaluate the model's ability to apply learned "
        "concepts to unfamiliar wording and scenarios."
    )

    selected = st.selectbox(
        "Select a generalization question",
        GENERALIZATION_QUESTIONS + ["Custom question"]
    )

    if selected == "Custom question":
        question = st.text_input(
            "Enter your own question"
        )
    else:
        question = selected

expected_answer = EXPECTED_ANSWERS.get(question)

if expected_answer:
    st.markdown("### Organization-defined expected answer")
    st.info(expected_answer)

# Display identical inference conditions

with st.expander("View controlled inference conditions"):

    st.markdown("**System prompt used by both models:**")

    st.code(
        "You are Qwen, created by Alibaba Cloud. "
        "You are a helpful assistant.",
        language="text"
    )

    st.write("Temperature: 0.0")
    st.write("Top P: 1.0")
    st.write("Maximum output tokens: 120")

    st.success(
        "Neither model receives an instruction "
        "to provide shorter answers."
    )

    st.caption(
        "Expected answers are used only for evaluation "
        "after inference. They are not sent to either model."
    )

# Live inference

if st.button(
    "Compare Model Behavior",
    type="primary",
    use_container_width=True
):

    if not question.strip():
        st.warning("Please enter a question.")

    else:

        with st.spinner(
            "Running live inference against both Bedrock models..."
        ):

            try:

                with ThreadPoolExecutor(max_workers=2) as executor:

                    base_future = executor.submit(
                        invoke_model, "base", question
                    )

                    fine_future = executor.submit(
                        invoke_model, "fine_tuned", question
                    )

                    base_result = base_future.result()
                    fine_result = fine_future.result()

                st.session_state["comparison"] = {
                    "mode": mode,
                    "question": question,
                    "expected": expected_answer,
                    "base": base_result,
                    "fine": fine_result
                }

            except Exception as error:

                st.session_state.pop("comparison", None)
                st.error(f"Inference failed: {error}")


# Display model responses

def display_result(title, subtitle, result, expected):

    st.header(title)
    st.caption(subtitle)

    st.markdown("#### Generated response")
    st.write(result["answer"])

    st.divider()

    col1, col2 = st.columns(2)

    col1.metric(
        "Output tokens",
        result["output_tokens"]
    )

    col2.metric(
        "Latency",
        f'{result["latency"]:.3f} s'
    )

    if result["finish_reason"] == "stop":
        st.success("Natural response completion")

    elif result["finish_reason"] == "length":
        st.warning("Maximum token limit reached")

    else:
        st.caption(
            f'Finish reason: {result["finish_reason"]}'
        )

    if expected is not None:

        if result["answer"].strip() == expected.strip():
            st.success("Exact organization-defined answer")

        else:
            st.warning("Not an exact match")

    else:
        st.caption(
            "No original training answer available "
            "for exact-match evaluation."
        )


# Show results only for the current selection

comparison = st.session_state.get("comparison")

if (
    comparison
    and comparison["question"] == question
    and comparison["mode"] == mode
):

    st.divider()
    st.markdown("### Live before-and-after comparison")

    st.write(comparison["question"])

    before, after = st.columns(2)

    with before:

        display_result(
            "Before Fine-Tuning",
            "Original Qwen2.5-0.5B-Instruct",
            comparison["base"],
            comparison["expected"]
        )

    with after:

        display_result(
            "After Fine-Tuning",
            "Organization-Specific Qwen V1",
            comparison["fine"],
            comparison["expected"]
        )

    st.divider()
    st.markdown("### Behavioral Adaptation Metrics")

    base_tokens = comparison["base"]["output_tokens"]
    fine_tokens = comparison["fine"]["output_tokens"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Original output tokens",
        base_tokens
    )

    col2.metric(
        "Customized output tokens",
        fine_tokens
    )

    if base_tokens > 0:

        reduction = (
            (base_tokens - fine_tokens)
            / base_tokens * 100
        )

        col3.metric(
            "Output token reduction",
            f"{reduction:.1f}%"
        )

    st.bar_chart({
        "Original model": [base_tokens],
        "Fine-tuned model": [fine_tokens]
    })

    st.caption(
        "Both models use identical generation parameters. "
        "Latency may include model initialization and retries."
    )

    if mode == "Implicit Behavioral Adaptation":

        st.info(
            "Differences in response length illustrate "
            "learned behavioral adaptation. Shorter answers "
            "do not necessarily indicate greater accuracy."
        )

    st.download_button(
        "Download comparison results",
        data=json.dumps(comparison, indent=2),
        file_name="qwen-behavior-comparison.json",
        mime="application/json"
    )


# Project architecture sidebar

with st.sidebar:

    st.header("Project Architecture")

    st.markdown("""
    **Organization-defined knowledge**
    - 21 curated training examples
    - Approved reference responses

    **Model customization**
    - Amazon SageMaker
    - Qwen2.5-0.5B-Instruct
    - LoRA fine-tuning
    - 540,672 trainable parameters
    - 0.1093% of total parameters

    **Security controls**
    - AWS IAM
    - Customer-managed KMS key
    - S3 SSE-KMS encryption
    - SHA-256 integrity verification
    - AWS CloudTrail

    **Model deployment**
    - Amazon Bedrock
    - Python inference harness
    - Streamlit interface
    """)

    st.divider()

    st.metric(
        "Original training examples",
        len(EXPECTED_ANSWERS)
    )

    st.caption(
        "Academic proof of concept using synthetic "
        "organization-defined knowledge."
    )

    st.warning(
        "Fine-tuning influences model behavior but does "
        "not guarantee exact responses or factual accuracy."
    )

st.divider()

st.caption(
    "Organization-Specific Controlled Fine-Tuning "
    "and Secure Deployment | CSCI E-90"
)
