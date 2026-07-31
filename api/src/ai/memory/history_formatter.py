class HistoryFormatter:

    def format(
        self,
        messages,
    ):

        history = []

        for message in messages:

            history.append(
                {
                    "role": message.role.value,
                    "content": message.content,
                }
            )

        return history