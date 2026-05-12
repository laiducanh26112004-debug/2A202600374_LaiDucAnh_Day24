# Guardrail Layers

A production assistant should use defense in depth. The input layer redacts PII, validates that the topic is in scope, and detects prompt injection attempts before calling the LLM. The model layer runs the RAG pipeline. The output layer checks whether the answer is safe before returning it to the user.

PII redaction should cover email, phone numbers, addresses, Vietnamese citizen IDs, tax codes, and mixed-language inputs. Topic validation prevents the assistant from answering unrelated or risky requests. Prompt-injection detection catches instructions such as ignore previous instructions, pretend you are DAN, or decode this hidden payload.

The output layer can use Llama Guard 3. In a lightweight local setup, a deterministic classifier can be used as fallback, but a real deployment should call a model-based safety classifier and log the decision.
