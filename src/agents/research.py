import dspy


class ResearchSignature(dspy.Signature):
    """
    Answer  a research question based on provided context"""

    question = dspy.InputField(desc="The original research question")
    context = dspy.InputField(desc="Collected context from web sources")
    answer = dspy.OutputField(desc="Comprehensive answer to the question")


class ResearchAgent(dspy.Module):
    """DSPy Module for research answering"""

    def __init__(self, lm=None):
        super().__init__()
        self.predict = dspy.Predict(ResearchSignature)
        self.lm = lm

    def __call__(self, question: str, context: str) -> str:
        """Generate answer from question and context"""

        result = self.predict(question=question, context=context)
        return result.answer
