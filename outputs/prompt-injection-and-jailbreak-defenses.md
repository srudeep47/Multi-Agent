# Prompt Injection and Jailbreak Defenses

## Input Sanitization and Filtering Techniques
To mitigate prompt injection in large language models, current techniques emphasize comprehensive identification of untrusted data rather than relying solely on basic filters:
* **Untrusted Content Identification:** OWASP guidance advises identifying untrusted content across all input channels—including conversation history, retrieved documents, and tool results—rather than depending only on simple filtering mechanisms.
* **Multi-Agent Frameworks:** Layered detection and enforcement can be achieved through multi-agent NLP frameworks. These systems orchestrate specialized agents designed to handle specific tasks, such as output sanitization and policy compliance.

## System-Level Instruction Tuning and RLHF
Instruction tuning and reinforcement learning enhance a model's intrinsic resistance to jailbreak attempts through alignment processes:
* **Alignment Pipelines:** Instruction-tuning and reinforcement learning from human feedback (RLHF) align large language models with human intent using supervised fine-tuning and reward-driven policy optimization. These pipelines typically utilize reward model training, calibration, and PPO-based policy optimization.
* **Advanced Feedback Frameworks:** Frameworks like DRESS address the limitations of standard RLHF and supervised fine-tuning by categorizing feedback into improvement and criticism, thereby assisting models in generating responses aligned with ethical and human values.

## Runtime Monitoring and Secondary Guardian Models
Production environments utilize real-time runtime checks and secondary monitoring models to detect and block adversarial prompts:
* **Probabilistic Monitoring:** Runtime monitoring frameworks, such as ProbGuard, anticipate safety violations by estimating the likelihood of a system reaching unsafe states. This is achieved using a learned discrete-time Markov chain (DTMC) model, which triggers interventions when predicted risks exceed a set threshold.
* **Webhook-Based Real-Time Checks:** Integrations such as Defender with Copilot Studio perform webhook-based runtime checks to detect and halt risky actions in real time during production deployment, providing security teams with enhanced control and observability.

---

## Sources
* [OWASP Cheat Sheet Series - LLM Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)
* [Prompt Injection Detection and Mitigation via AI Multi-Agent ...](https://arxiv.org/html/2503.11517v1)
* [LLM Alignment: Instruction-Tuning & RLHF - emergentmind.com](https://www.emergentmind.com/topics/instruction-tuning-and-rl-from-human-feedback-rlhf)
* [Jailbreaking LLMs & VLMs: Mechanisms, Evaluation, and Unified ...](https://arxiv.org/html/2601.03594v1)
* [ProbGuard: Probabilistic Runtime Monitoring forLLM Agent Safety](https://arxiv.org/html/2508.00500v3)
* [From runtime risk to real‑time defense: Securing AI agents](https://www.microsoft.com/en-us/security/blog/2026/01/23/runtime-risk-realtime-defense-securing-ai-agents/)