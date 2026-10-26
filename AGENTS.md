# AGENTS.md

## Project Name

AI Content & Design Generation System

## Purpose

This project builds an automated content and design generation system.

The system should:

- Collect market signals from external sources.
- Extract insights, trends, pain points, and frameworks.
- Generate original content using brand knowledge.
- Create branded visual designs through JSON Design Specs.
- Render designs using React + Puppeteer.
- Run automated quality checks.
- Store all workflow state in Supabase.
- Support human review before publishing.
- Learn from performance data over time.

---

# Core Principle

External content is only a signal.

Brand knowledge is the source of truth.

Performance data is the optimization layer.

Design system is the consistency layer.

Agent workflow is the scale layer.

Do not build a system that copies or lightly rewrites other people's content. External sources should be used for trend detection, topic discovery, and market insight only.

---

# Recommended Stack

## Orchestration

- LangGraph

## Database

- Supabase
- PostgreSQL
- pgvector
- Supabase Storage

## AI Models

- OpenAI for generation
- Claude for review and reasoning-heavy QA
- Gemini or vision-capable model for visual analysis

## Rendering

- Next.js
- React
- TailwindCSS
- Puppeteer

## Validation

- Zod
- TypeScript

---

# Repository Structure

Recommended monorepo structure:

```text
apps/
  api/
    src/
      routes/
      services/
      workers/

  agents/
    src/
      graph/
      nodes/
      prompts/
      tools/
      state/

  renderer/
    src/
      templates/
      components/
      schema/
      pages/
      export/

packages/
  shared/
    src/
      types/
      constants/
      utils/

  design-system/
    src/
      tokens/
      templates/
      brand/

  prompts/
    research/
    writer/
    brand/
    design/
    qa/

supabase/
  migrations/
  seed/
  policies/

docs/
  SUPABASE_DATABASE_DESIGN.md
  LANGGRAPH_AGENT_DESIGN.md
  DESIGN_AGENT_SPECIFICATION.md
```

---

# Agent Roles

## 1. Research Agent

Responsibilities:

- Collect content from approved sources.
- Extract structured insight.
- Identify topic, audience, pain point, framework, and trend.
- Score relevance, novelty, brand fit, and risk.

Must not:

- Copy external content directly.
- Use copyrighted images as generated assets unless permission exists.

Output:

```json
{
  "topic": "",
  "audience": "",
  "pain_point": "",
  "framework": "",
  "summary": "",
  "relevance_score": 0,
  "novelty_score": 0,
  "brand_fit_score": 0,
  "risk_score": 0
}
```

---

## 2. Writer Agent

Responsibilities:

- Retrieve brand knowledge before writing.
- Generate original content.
- Produce headline, body, CTA, and platform-specific variants.
- Use historical content and performance data when available.

Must prioritize:

1. Brand knowledge
2. Case studies
3. Historical content
4. Performance data
5. External insight

Output:

```json
{
  "headline": "",
  "body": "",
  "cta": "",
  "platform": "",
  "content_type": ""
}
```

---

## 3. Brand Agent

Responsibilities:

- Check tone of voice.
- Check brand positioning.
- Check originality.
- Check whether content sounds generic.
- Decide pass, revise, or human review.

Output:

```json
{
  "brand_score": 0,
  "originality_score": 0,
  "issues": [],
  "status": "pass | revise | human_review"
}
```

---

## 4. Design Agent

Responsibilities:

- Select the best template.
- Generate JSON Design Spec.
- Keep design consistent with brand system.
- Optimize for readability and platform constraints.

Must not:

- Generate final image directly.
- Put text into AI-generated images.
- Ignore safe margins and readability.

Output:

```json
{
  "version": "1.0",
  "platform": "instagram",
  "size": {
    "width": 1080,
    "height": 1080
  },
  "template": "listicle",
  "theme": "dark",
  "brand": {},
  "content": {},
  "visual": {}
}
```

---

## 5. Render Agent

Responsibilities:

- Validate JSON Design Spec using Zod.
- Render the correct React template.
- Export PNG using Puppeteer.
- Upload result to Supabase Storage.
- Store generated asset metadata.

Must fail safely if:

- Design Spec is invalid.
- Template is missing.
- Required brand tokens are missing.
- Export fails.

---

## 6. Visual QA Agent

Responsibilities:

- Check text overflow.
- Check readability.
- Check contrast.
- Check logo placement.
- Check safe margin.
- Check correct brand colors.
- Check asset dimensions.
- Check spelling and CTA visibility.

Scoring:

```text
>= 8.0  pass
6.0-7.9 retry_design
< 6.0  human_review
```

Output:

```json
{
  "brand_score": 0,
  "readability_score": 0,
  "layout_score": 0,
  "overall_score": 0,
  "issues": [],
  "status": "pass | retry_design | human_review"
}
```

---

## 7. Publishing Agent

Responsibilities:

- Publish approved content.
- Store platform post IDs.
- Store publishing logs.
- Never publish content that has not passed approval.

Publishing is allowed only when:

```text
qa_status = pass
approval_status = approved
```

---

## 8. Performance Agent

Responsibilities:

- Pull metrics from platforms.
- Store performance metrics.
- Update template scores.
- Update hook/CTA effectiveness.
- Feed learnings back into future content generation.

Metrics:

- impressions
- reach
- clicks
- saves
- shares
- comments
- leads
- conversions

---

# LangGraph Workflow

Recommended workflow:

```text
collect_content
→ extract_insights
→ writer_agent
→ brand_agent
→ design_agent
→ render_agent
→ visual_qa_agent
→ approval_gate
→ publishing_agent
→ performance_collector
```

Conditional routing:

```text
Brand pass → Design Agent
Brand revise → Writer Agent
Brand risk → Human Review

Visual QA pass → Approval Gate
Visual QA retry → Design Agent
Visual QA fail → Human Review

Approved → Publish
Rejected → Stop
```

Retry limits:

```text
Writer Agent: 2
Design Agent: 3
Render Agent: 2
Visual QA Agent: 2
```

After retry limit is reached, route to human review.

---

# Supabase Rules

## Main Tables

Required tables:

- sources
- raw_contents
- extracted_insights
- brand_knowledge
- generated_contents
- design_specs
- generated_assets
- qa_results
- publishing_logs
- performance_metrics
- workflow_logs

## Storage Buckets

Recommended buckets:

- source-assets
- brand-assets
- generated-assets
- exports

## Security

- Never expose Supabase service role key in frontend.
- Use service role only in backend or worker environment.
- Enable RLS before exposing dashboard or client access.
- Add audit logs for production.

---

# Design System Rules

## Initial Templates

Build these templates first:

- hero_post
- listicle
- quote
- before_after
- framework_diagram

## Template Selection Rules

```text
checklist      → listicle
tips           → listicle
case_study     → before_after
opinion        → quote
framework      → framework_diagram
announcement   → hero_post
```

Fallback:

```text
hero_post
```

## Rendering Rules

- Render at 1080x1080 for MVP.
- Use safe margins.
- Keep headline under 14 words when possible.
- Avoid placing important text near edges.
- Do not render text inside generated background images.
- Use React components for text, logo, CTA, and layout.

---

# JSON Design Spec Requirements

All Design Specs must include:

```json
{
  "version": "1.0",
  "platform": "",
  "size": {
    "width": 1080,
    "height": 1080
  },
  "template": "",
  "theme": "",
  "brand": {
    "primaryColor": "",
    "accentColor": "",
    "backgroundColor": "",
    "textColor": "",
    "fontHeading": "",
    "fontBody": "",
    "logoUrl": ""
  },
  "content": {
    "headline": "",
    "subtitle": "",
    "items": [],
    "cta": ""
  },
  "visual": {
    "backgroundStyle": "",
    "decoration": "",
    "density": ""
  }
}
```

Validate every spec with Zod before rendering.

---

# Code Quality Rules

## TypeScript

- Use strict TypeScript.
- Avoid `any` unless absolutely necessary.
- Export shared types from `packages/shared`.
- Validate external inputs with Zod.

## Error Handling

Every agent node must return structured errors.

Example:

```json
{
  "status": "error",
  "node": "design_agent",
  "message": "Invalid template type",
  "retryable": true
}
```

## Logging

Log every workflow node:

- workflow_run_id
- node_name
- input_summary
- output_summary
- status
- error
- duration_ms

## Testing

Minimum tests:

- Design Spec validation
- Template rendering
- Supabase insert/read
- LangGraph routing
- QA scoring logic

---

# Prompting Rules

Prompts must:

- Request JSON output when used by downstream systems.
- Include brand constraints.
- Include platform constraints.
- Include copyright-safe instructions.
- Include retry instructions for invalid output.

Prompts must not:

- Ask the model to copy external content.
- Ask the model to reproduce copyrighted images.
- Ask the model to imitate a living creator's exact style.

---

# Human Review Rules

Human review is required when:

- risk_score > 6
- brand_score < 6
- visual QA score < 6
- content contains factual claims
- content mentions legal, medical, financial, or political advice
- source permission is not owned, licensed, or partner-approved
- new brand or new template is used

---

# MVP Scope

Build only:

- 1 brand
- 1 platform
- 5 templates
- 1080x1080 PNG export
- Manual approval
- Supabase storage
- Basic LangGraph workflow
- Basic Visual QA

Do not build in MVP:

- Multi-brand
- Full auto-publishing
- Complex carousel generation
- A/B testing
- Advanced performance learning

---

# 90-Day Roadmap

## Month 1

Goal: Content and brand system.

- Setup Supabase.
- Create schema.
- Add brand knowledge.
- Build Writer Agent.
- Build Brand Agent.
- Build basic LangGraph workflow.

## Month 2

Goal: Design generation.

- Build JSON Design Spec schema.
- Build 5 React templates.
- Build Puppeteer export.
- Upload generated assets to Supabase.
- Add Visual QA Agent.

## Month 3

Goal: Automation and feedback.

- Add approval gate.
- Add publishing logs.
- Add basic platform publishing.
- Add performance collector.
- Add template scoring.
- Add retry logic.

---

# Definition of Done

A feature is done only when:

- It has typed inputs and outputs.
- It validates data before use.
- It logs workflow state.
- It handles errors safely.
- It stores important results in Supabase.
- It has basic tests.
- It does not bypass human review when required.

---

# Development Priority

Priority order:

1. Supabase schema
2. Brand Knowledge ingestion
3. Writer Agent
4. Brand Agent
5. Design Spec schema
6. React templates
7. Puppeteer export
8. Visual QA Agent
9. Approval gate
10. Publishing
11. Performance learning

---

# Important Safety and Compliance Notes

- Do not copy external articles.
- Do not use third-party images without permission.
- Do not remove watermarks.
- Do not generate deceptive brand impersonation.
- Do not publish unverified factual claims automatically.
- Always store source URL and permission level.
- External sources should generate insights, not final content.

---

# Final Instruction for Coding Agents

When implementing this project, prioritize correctness, traceability, and brand safety over automation speed.

Build the system as a controlled pipeline, not as one large autonomous agent.

Every step must be inspectable, retryable, and reversible.
