from setuptools import setup, find_packages

setup(
    name="generative-ai-code-generator",
    version="0.1.0",
    description="Code Generator following Generative AI Project Structure",
    packages=find_packages(),
    python_requires=">=3.12",
    install_requires=[
        "asyncclick>=8.1.8",
        "click>=8.1.8",
        "httpx>=0.28.1",
        "httpx-sse>=0.4.0",
        "langchain-google-genai>=2.1.12",
        "langgraph>=0.3.18",
        "pydantic>=2.10.6",
        "sse-starlette>=2.2.1",
        "starlette>=0.46.1",
        "uvicorn>=0.34.0",
        "jwcrypto>=1.5.6",
        "pyjwt>=2.10.1",
        "langchain-mcp-adapters>=0.1.8",
        "fastmcp>=2.10.6",
        "confluent-kafka",
        "fastapi",
        "kafka-python",
        "python-dotenv",
        "pyyaml",
    ],
    extras_require={
        "dev": [
            "pytest>=8.3.5",
            "pytest-mock>=3.14.0",
            "ruff>=0.11.2",
        ]
    },
)