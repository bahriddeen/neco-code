import json

import anthropic
from anthropic.types import ToolParam
from termcolor import colored

from tools import edit_file_definition, list_files_definition, read_file_definition


class NecoAgent:
    def __init__(self):
        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        # Every tool Claude is allowed to use. Add a ToolDefinition here to give it a new ability.
        self.tools = [
            edit_file_definition,
            read_file_definition,
            list_files_definition,
        ]

    def get_message(self):
        try:
            user_input = input()
            return user_input, bool(user_input)
        except EOFError:
            return "", False

    def run(self):
        # The API remembers nothing between requests, so this list holds the
        # whole chat and is sent in full every time.
        conversation = []
        print("Chat with Claude (use 'ctrl-d' to quit)")

        # False while Claude is in the middle of using tools: its turn isn't over yet.
        read_user_input = True
        while True:
            if read_user_input:
                print(colored("You: ", "blue"), end="")

                user_input, ok = self.get_message()
                if not ok:
                    break

                user_message = {
                    "role": "user",
                    "content": [{"type": "text", "text": user_input}],
                }
                conversation.append(user_message)

            message = self.run_inference(conversation)
            # Save Claude's whole reply, not just its text. The tool results we
            # send next refer to the tool calls in it by id, so those calls must
            # already be in the history.
            conversation.append({"role": "assistant", "content": message.content})

            # A reply is a list of blocks: "text" is something to show the user,
            # "tool_use" is a request to run a tool. Other block types (such as
            # "thinking") need no action here; they stay in the history above.
            tool_results = []
            for content in message.content:
                if content.type == "text":
                    print(colored("Claude:", "yellow"), f" {content.text}")
                elif content.type == "tool_use":
                    # content.input is already a dict; the tools take it as a JSON string.
                    result = self.execute_tool(
                        content.id, content.name, json.dumps(content.input)
                    )
                    tool_results.append(result)

            # No tool calls means Claude has finished answering.
            if not tool_results:
                read_user_input = True
                continue

            # Tool results go back in a "user" message: from Claude's side,
            # everything that isn't Claude comes from the user.
            read_user_input = False
            conversation.append({"role": "user", "content": tool_results})

    def execute_tool(self, tool_id, name, input_data):
        for tool in self.tools:
            if tool.name == name:
                print(colored("tool:", "green"), f" {name}({input_data})")
                result, error = tool.function(input_data)

                if error:
                    return {
                        "type": "tool_result",
                        "tool_use_id": tool_id,
                        "content": error,
                        "is_error": True,
                    }

                return {
                    "type": "tool_result",
                    "tool_use_id": tool_id,
                    "content": result,
                    "is_error": False,
                }

        return {
            "type": "tool_result",
            "tool_use_id": tool_id,
            "content": "tool not found",
            "is_error": True,
        }

    def run_inference(self, conversation):
        # Claude only sees each tool's name, description and input schema,
        # never the Python function. The description is how it decides when
        # to use a tool, so it is worth writing well.
        tools: list[ToolParam] = [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema,
            }
            for tool in self.tools
        ]

        return self.client.messages.create(
            model="claude-opus-5-5",
            max_tokens=8000,  # the longest a single reply may be
            messages=conversation,
            tools=tools,
        )


def main():
    neco_agent = NecoAgent()
    neco_agent.run()


if __name__ == "__main__":
    main()
