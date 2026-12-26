from dataclasses import dataclass
from typing import Literal

Role = Literal['user', 'system', 'assistant']

@dataclass
class ChatMessage:
    role: Role
    content: str
    
    def to_dict(self):
        return {'role': self.role, 'content': self.content}

def build_prompt(task: str, context: str | None = None, tone: str = 'simple'):
    parts: list[str] = [f'task: {task}']
    if context:
        parts.append(f'context: {context}')
    parts.append(f'Answer in a {tone} English.')
    return '\n'.join(parts)

def count_words(text):
    return len(text.split())

class Conversation:
    
    def __init__(self, system_prompt):
        self.system_prompt = system_prompt
        self.messages: list[ChatMessage] = []
        
    def add(self, role, content):
        if not content.strip():
            raise ValueError('Content cannot be empty or whitespace')
        self.messages.append(ChatMessage(role, content))
        
    def api_messages(self):
        return [m.to_dict() for m in self.messages]
    
    def __len__(self):
        return len(self.messages)
    
if __name__ == '__main__':
    prompt = build_prompt(
        task = 'write a short story about a robot learning to love',
        context = 'The robot is a household assistant who has never experienced emotions before.'
    )
    print(prompt)
    print(f'Words: {count_words(prompt)}')
    
    chat = Conversation(system_prompt=prompt)
    chat.add('user', 'Can you tell me a story about this robot?')
    chat.add('assistant', 'Once upon a time, there was a robot named R1 who lived in a small house.')
    print(f"Messages stored: {len(chat)}")
    print(chat.api_messages())
    