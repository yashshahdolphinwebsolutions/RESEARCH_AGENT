"""
Seed script: Populates ChromaDB with company knowledge base documents.

Run:
    python scripts/seed_chromadb.py
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.chromadb_service.service import ChromaDBService

KNOWLEDGE_DOCUMENTS = [
    {
        "id": "tech_stack_frontend",
        "text": (
            "Frontend technologies and services we support include ReactJS, Next.js, "
            "Angular Development, Vue JS Development, Webflow Development, "
            "WordPress Development, Drupal Development, UI/UX Design, "
            "TailwindCSS, Material UI, Bootstrap, and responsive web applications."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "frontend"},
    },
    {
        "id": "tech_stack_backend",
        "text": (
            "Backend technologies and services include Python, Django, Flask, "
            "FastAPI, NodeJS Development, PHP Development, Laravel Development, "
            "Express.js, REST API development, and scalable backend systems."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "backend"},
    },
    {
        "id": "tech_stack_mobile",
        "text": (
            "Mobile app development technologies include Android App Development, "
            "iOS App Development, Flutter Development, and React Native App Development."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "mobile"},
    },
    {
        "id": "tech_stack_ecommerce",
        "text": (
            "Ecommerce development services include Magento Development, "
            "Magento 2 Development, Magento 2 Upgrade, Magento 2 Migration, "
            "Magento 2 PWA, Magento 2 Integration, Magento 2 Extension Development, "
            "Shopify Development, WooCommerce Development, Shopware Development, "
            "Shopware Plugin Development, Shopware Theme Development, "
            "and Hyvä Theme Development."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "ecommerce"},
    },
    {
        "id": "tech_stack_ai_agents",
        "text": (
            "AI and automation services include AI Agent Creation, AI Chatbot Development, "
            "LLM integrations, OpenAI API integration, LangChain, RAG pipelines, "
            "workflow automation, vector database integrations, and intelligent assistants."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "ai_agents"},
    },
    {
        "id": "tech_stack_database",
        "text": (
            "Supported databases and storage technologies include PostgreSQL, MySQL, "
            "MongoDB, Redis, Elasticsearch, and ChromaDB for vector storage and AI applications."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "database"},
    },
    {
        "id": "tech_stack_cloud",
        "text": (
            "Cloud and DevOps technologies we support include AWS, Google Cloud Platform (GCP), "
            "Microsoft Azure, Docker, Kubernetes, GitHub Actions, CI/CD pipelines, "
            "and scalable cloud deployments."
        ),
        "metadata": {"category": "tech_stack", "subcategory": "cloud"},
    },
    {
        "id": "security_standards",
        "text": (
            "Security requirements: All APIs must use JWT authentication. Passwords "
            "hashed with bcrypt (min rounds: 12). Input sanitization required on all "
            "endpoints. Rate limiting mandatory for public APIs. HTTPS enforced in "
            "production. Secrets stored in environment variables or AWS Secrets Manager."
        ),
        "metadata": {"category": "standards", "subcategory": "security"},
    },
    {
        "id": "standard_questions_ai",
        "text": (
            "Standard questions for AI/ML projects: Is GPU infrastructure required? "
            "What is the preferred model hosting (OpenAI API, self-hosted, Ollama)? "
            "Is vector database needed? What is the dataset size and update frequency? "
            "Is real-time inference required?"
        ),
        "metadata": {"category": "questions", "subcategory": "ai_ml"},
    },
    {
        "id": "standard_questions_ecommerce",
        "text": (
            "Standard questions for ecommerce projects: Which payment gateway "
            "(Stripe, Razorpay, PayPal)? Is multi-currency support needed? "
            "What inventory management system? Is there a mobile app requirement? "
            "What shipping/logistics integrations are needed?"
        ),
        "metadata": {"category": "questions", "subcategory": "ecommerce"},
    },
    {
        "id": "architecture_standards",
        "text": (
            "Architecture guidelines: Use microservices for large-scale projects. "
            "RESTful APIs for external communication. Internal services may use gRPC. "
            "Event-driven architecture with Celery + Redis for async jobs. "
            "All services must expose health check endpoints."
        ),
        "metadata": {"category": "standards", "subcategory": "architecture"},
    },
    {
        "id": "development_guidelines",
        "text": (
            "Development standards: Python 3.11+, Node.js 20+. Follow PEP8 for Python. "
            "ESLint + Prettier for JS/TS. Unit test coverage minimum 70%. "
            "All APIs must have OpenAPI/Swagger documentation. Git branching: "
            "main, develop, feature/*, hotfix/*."
        ),
        "metadata": {"category": "standards", "subcategory": "development"},
    },
]


def seed():
    service = ChromaDBService()
    print(f"Seeding {len(KNOWLEDGE_DOCUMENTS)} documents into ChromaDB...")
    service.add_documents_bulk(KNOWLEDGE_DOCUMENTS)
    count = service.collection_count()
    print(f"✅ ChromaDB collection now has {count} documents.")


if __name__ == "__main__":
    seed()
