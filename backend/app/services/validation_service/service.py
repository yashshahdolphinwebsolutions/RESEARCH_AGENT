# Company-supported technology stack
# Used by the validation service to check customer requirements

SUPPORTED_STACK = {
    "frontend": [
        "react", "reactjs", "next.js", "nextjs", "vue", "vuejs", "angular",
        "svelte", "html", "css", "javascript", "typescript",
    ],
    "backend": [
        "flask", "django", "fastapi", "node.js", "nodejs", "express",
        "spring boot", "springboot", "laravel", ".net", "dotnet", "rails",
    ],
    "database": [
        "postgresql", "postgres", "mysql", "sqlite", "mongodb", "redis",
        "dynamodb", "firebase", "supabase", "elasticsearch",
    ],
    "cloud": [
        "aws", "amazon web services", "gcp", "google cloud", "azure",
        "microsoft azure", "vercel", "netlify", "heroku", "digitalocean",
    ],
    "ai_ml": [
        "openai", "langchain", "chromadb", "ollama", "hugging face",
        "tensorflow", "pytorch", "scikit-learn", "anthropic", "claude",
    ],
    "devops": [
        "docker", "kubernetes", "github actions", "gitlab ci", "jenkins",
        "terraform", "ansible", "nginx", "prometheus", "grafana",
    ],
}


class ValidationService:
    """
    Compares the customer's detected tech stack against
    the company's supported technology list.
    """

    def validate(self, analysis: dict) -> dict:
        unsupported = []
        supported = []

        checks = {
            "frontend": analysis.get("frontend"),
            "backend": analysis.get("backend"),
            "database": analysis.get("database"),
            "cloud": analysis.get("cloud"),
        }

        for category, tech in checks.items():
            if not tech:
                continue
            if isinstance(tech, dict):
                tech_str = tech.get("proposed") or " ".join(str(v) for v in tech.values())
            elif isinstance(tech, list):
                tech_str = ", ".join(str(t) for t in tech)
            else:
                tech_str = str(tech)
            
            tech_lower = tech_str.lower()
            supported_list = SUPPORTED_STACK.get(category, [])
            if any(s in tech_lower for s in supported_list):
                supported.append({"category": category, "tech": tech_str})
            else:
                unsupported.append({"category": category, "tech": tech_str})

        return {
            "is_supported": len(unsupported) == 0,
            "supported": supported,
            "unsupported": unsupported,
            "needs_human_review": len(unsupported) > 0,
            "message": (
                "All technologies are supported."
                if not unsupported
                else f"Unsupported technologies detected: {[u['tech'] for u in unsupported]}"
            ),
        }
