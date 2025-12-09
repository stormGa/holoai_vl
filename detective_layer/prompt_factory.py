class PromptFactory:
    """
    Constructs the 'Cheating Prompt' for the VLM.
    Combines identified faces with the visual query.
    """
    @staticmethod
    def create_prompt(identities: list) -> str:
        if not identities:
            return "Describe what the person in the image is doing in detail."
        
        names_str = ", ".join(identities)
        # Injection!
        return f"System Recognition detected these people: [{names_str}]. Based on this, describe what {names_str} is doing in this image."
