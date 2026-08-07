from enum import Enum


class ChatIntent(str, Enum):
    """
    High-level user intent.

    Intent identifies the user's objective,
    independent of any specific knowledge source,
    provider, or connector.
    """

    # Ask questions using enterprise knowledge
    KNOWLEDGE = "knowledge"

    # Analyze existing information
    ANALYZE = "analyze"

    # Generate new content
    GENERATE = "generate"

    # Execute actions or workflows
    AUTOMATION = "automation"

    # General conversation
    CONVERSATION = "conversation"

    # Unable to classify
    UNKNOWN = "unknown"
    