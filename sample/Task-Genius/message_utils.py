def print_messages(messages, reversed=True) -> None:
    """
    Prints the OpenAI messages in a formatted manner.

    Args:
        messages (object): An object containing a list of message data.
        reversed (bool, optional): If True, prints the messages in reverse order. Defaults to True.

    Returns:
        None

    The function iterates over the messages and prints each message's role and content.
    - If `reversed` is True, it iterates over the messages in reverse order.
    - For each message, it prints the role in uppercase followed by the content text.
    - For more details, see: https://platform.openai.com/docs/api-reference/messages/listMessages
    """
    for index, message in enumerate(messages.data[::-1]) if reversed else enumerate(messages.data):
        if message.role.upper() == "ASSISTANT":
            print(f"    {index}. {message.role.upper()} : {message.content[0].text.value}\n")
            print(message.content[0].text)
            print("="* 40)
        else:
            print(f"{index}. {message.role.upper()} : {message.content[0].text.value}")
      