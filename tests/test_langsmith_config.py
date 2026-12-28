import os
from dotenv import load_dotenv


def test_langsmith_configuration():

    load_dotenv(override=True)

    assert os.getenv("LANGSMITH_TRACING") == "true"
    assert os.getenv("LANGSMITH_API_KEY")
    assert os.getenv("LANGSMITH_PROJECT") == "helpdesk"

    assert (
        os.getenv("LANGSMITH_ENDPOINT")
        == "https://aws.api.smith.langchain.com"
    )

    print("\nLangSmith AWS configuration loaded successfully!")