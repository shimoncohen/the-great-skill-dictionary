# Skill graph

- [⚙️ Automation & Scheduling](#%EF%B8%8F-automation--scheduling)
- [🌐 Web Development](#-web-development)
- [🎨 Design & Frontend](#-design--frontend)
- [💼 Business & Productivity](#-business--productivity)
- [📄 Documents](#-documents)
- [📊 Data & Analytics](#-data--analytics)
- [📚 Documentation](#-documentation)
- [🔍 Research](#-research)
- [🔒 Security](#-security)
- [🖥️ Backend](#%EF%B8%8F-backend)
- [🛠️ Engineering Workflow](#%EF%B8%8F-engineering-workflow)
- [🤖 Agents & Orchestration](#-agents--orchestration)
- [🧩 Meta](#-meta)
- [🧪 Testing](#-testing)

How listed skills relate, one graph per category. A relation between two categories appears in both. Solid lines join skills that go well together, dotted lines join alternatives, and arrows point from a skill to one it replaces or requires. Each skill's file declares its relations ([relations.md](relations.md)); `generate` writes this page from them.

## ⚙️ Automation & Scheduling

```mermaid
graph LR
    agent_browser["agent-browser"] -.-|alternative to| playwright_cli["playwright-cli"]
    webapp_testing["webapp-testing"] -.-|alternative to| playwright_cli["playwright-cli"]
```

## 🌐 Web Development

```mermaid
graph LR
    brand_guidelines["brand-guidelines"] ---|pairs with| web_artifacts_builder["web-artifacts-builder"]
```

## 🎨 Design & Frontend

```mermaid
graph LR
    frontend_design["frontend-design"] ---|pairs with| web_design_guidelines["web-design-guidelines"]
```

## 💼 Business & Productivity

```mermaid
graph LR
    brand_guidelines["brand-guidelines"] ---|pairs with| web_artifacts_builder["web-artifacts-builder"]
```

## 📄 Documents

```mermaid
graph LR
    doc_coauthoring["doc-coauthoring"] ---|pairs with| docx["docx"]
    exploratory_data_analysis["exploratory-data-analysis"] ---|pairs with| xlsx["xlsx"]
```

## 📊 Data & Analytics

```mermaid
graph LR
    exploratory_data_analysis["exploratory-data-analysis"] ---|pairs with| xlsx["xlsx"]
```

## 📚 Documentation

```mermaid
graph LR
    doc_coauthoring["doc-coauthoring"] ---|pairs with| docx["docx"]
```

## 🔍 Research

```mermaid
graph LR
    deep_research["deep-research"] -.-|alternative to| literature_review["literature-review"]
```

## 🔒 Security

```mermaid
graph LR
    differential_review["differential-review"] ---|pairs with| semgrep["semgrep"]
```

## 🖥️ Backend

```mermaid
graph LR
    python_observability["python-observability"] ---|pairs with| observability["observability"]
    rc_axum["rc-axum"] ---|pairs with| rc_sqlx["rc-sqlx"]
```

## 🛠️ Engineering Workflow

```mermaid
graph LR
    brainstorming["brainstorming"] -->|requires| writing_plans["writing-plans"]
    karpathy_guidelines["karpathy-guidelines"] -.-|alternative to| ponytail_lite["ponytail-lite"]
    systematic_debugging["systematic-debugging"] ---|pairs with| test_driven_development["test-driven-development"]
    writing_plans["writing-plans"] ---|pairs with| subagent_driven_development["subagent-driven-development"]
    writing_skills["writing-skills"] -->|requires| test_driven_development["test-driven-development"]
```

## 🤖 Agents & Orchestration

```mermaid
graph LR
    writing_plans["writing-plans"] ---|pairs with| subagent_driven_development["subagent-driven-development"]
```

## 🧩 Meta

```mermaid
graph LR
    find_skills["find-skills"] ---|pairs with| skill_creator["skill-creator"]
    skill_creator["skill-creator"] ---|pairs with| writing_skills["writing-skills"]
    writing_skills["writing-skills"] -->|requires| test_driven_development["test-driven-development"]
    writing_skills["writing-skills"] ---|pairs with| find_skills["find-skills"]
```

## 🧪 Testing

```mermaid
graph LR
    webapp_testing["webapp-testing"] -.-|alternative to| playwright_cli["playwright-cli"]
```
