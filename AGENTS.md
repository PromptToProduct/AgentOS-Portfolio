# AgentOS project rules

## Cost and tools

- Keep additional project expenditure at ₹0. Use the existing hardware. Require no new purchases, trials, subscriptions, paid hosting, or metered API calls.
- Use Ollama with `qwen3:4b` as the initial local model. Continue is an optional VS Code development aid. Existing ChatGPT, Claude, and Gemini subscriptions may be used for development within their included limits. The application must run without access to those subscriptions.
- Favor free open-source dependencies with licenses compatible with intended commercial use. Check licenses before adopting or distributing dependencies and models. Keep local inference and core workflows usable when external services are unavailable.

## Working agreements

- Keep AgentOS in its own Git repository. Preserve existing work. Get explicit approval before overwriting existing user work or publishing project content, including pushing to GitHub.
- Keep credentials, private prompts, personal data, and production records out of Git. Use synthetic demo inputs and keep the initial service bound to loopback.
- Review changes for security and privacy. Treat prompts, model output, and retrieved text as untrusted. Enforce action permissions in application code and require explicit human approval before any external side effect.
- Validate deliverables before handoff. Run applicable syntax, functional, dependency, security, and documentation checks. Fix defects and rerun affected checks. Report what passed, what failed, and what could not be tested.
- Build toward industrial use cases and measurable adaptive learning. Keep a genuine Git history. The portfolio-wide 50,000+ meaningful-line ambition is a planning target. Prioritize working features, tests, and documentation over line count.
