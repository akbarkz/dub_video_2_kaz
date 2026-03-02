import ollama

OLLAMA_MODEL = "minimax-m2.5:cloud"

def translate_to_kaz(text):
    prompt = (
        f"You are a professional English (en) to Kazakh (kk) translator. "
        f"Your goal is to accurately convey the meaning and nuances of the original English text "
        f"while adhering to Kazakh grammar, vocabulary, and cultural sensitivities. "
        f"Produce only the Kazakh translation, without any additional explanations or commentary. "
        f"Translate 'Peppa Pig' as 'Торай Пеппа', 'Peppa' as 'Пеппа', 'Mummy Pig' as 'Шошқа мама', 'Daddy Pig' as 'Шошқа папа', 'Mummy' as 'мама', 'Daddy' as 'папа', 'Mr Potato' as 'Мистер Картоп', 'Granny Pig' as 'Шошқа әже', 'Grandpa Pig' as 'Шошқа ата', 'Grandpa' as 'ата', 'Granny' as 'әже', 'Richard Rabbit' as 'Көжек Ричард', 'Suzie Sheep' as 'Қозы Сьюзи'."
    )

    # Forcing CPU here keeps VRAM open for VoxCPM
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': f'Translate: {text}'},
        ],
        options={'temperature': 0, 'num_gpu': 0}
    )

    return response['message']['content'].strip()