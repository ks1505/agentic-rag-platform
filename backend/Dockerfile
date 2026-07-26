FROM python:3.10-slim

# Install system dependencies required for docling, postgres client, and build-essential
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    git \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

# Pre-install pip and package dependencies
RUN pip install --no-cache-dir --upgrade pip

# Stage 1: install heavy pinned LangChain/CrewAI stack first (avoids resolver backtracking)
RUN pip install --no-cache-dir --use-deprecated=legacy-resolver \
    langchain==0.2.17 \
    langchain-core==0.2.43 \
    langchain-community==0.2.19 \
    langchain-openai==0.1.25 \
    crewai==0.63.6 \
    crewai-tools==0.12.1 \
    ragas==0.1.21

# Stage 2: install remaining packages
RUN pip install --no-cache-dir --use-deprecated=legacy-resolver -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
