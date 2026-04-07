import dspy


class PlannerSignature(dspy.Signature):
    """Plan research steps and reflect on progress.
    Given the research question and current findings, decide:
    1. What search queries to run next
    2. Whether more research is needed
    3. How to synthesize findings
    """

    question = dspy.InputField(desc="The original research question")
    current_findings = dspy.InputField(desc="What has been found so far")
    history = dspy.InputField(desc="Previous search queries")
    next_action = dspy.OutputField(
        desc="Action to take: 'continue' if more research needed, 'finish' if done"
    )
    next_queries = dspy.OutputField(
        desc="Next search queries to execute (comma-separated)"
    )
    reflection = dspy.OutputField(desc="Reflection on current progress")


class PlannerAgent(dspy.Module):
    """DSPy module for planning research steps"""

    def __init__(self, lm=None):
        super().__init__()
        self.predict = dspy.Predict(PlannerSignature)
        self.lm = lm

    def __call__(
        self, question: str, current_findings: str, history: list[str]
    ) -> dict:
        """Plan next research steps"""
        history_str = ", ".join(history) if history else "None yet"

        result = self.predict(
            question=question,
            current_findings=current_findings,
            history=history_str,
        )

        return {
            "next_action": result.next_action,
            "next_queries": result.next_queries,
            "reflection": result.reflection,
        }
